"""Generic, registry-based visitor for VibeIR nodes.

Why a registry instead of ``accept()`` on every IR node?
-------------------------------------------------------
The classic "double dispatch" pattern adds ``def accept(self, visitor)`` to
every node class.  That is a bad fit here:

* ``vibeir.py`` is a *shared contract* owned by another agent.  We are not
  allowed to edit it, and forcing nine dataclasses to know about every visitor
  would couple the data model to the tools that read it.
* It is pure boilerplate.  Every new node kind would mean editing the class,
  editing a base class, and then editing every visitor anyway.
* Different tools want different behaviour (a backend, a linter, a counter).
  With ``accept()`` each tool must invent its own visitor protocol; with a
  registry each tool simply registers the keys it cares about and lets
  :meth:`Visitor.fallback` deal with the rest.

Keeping dispatch outside the nodes means new ``Expr.kind`` values keep working
without touching ``vibeir.py``: an unhandled kind lands in ``fallback`` instead
of crashing, and a handled kind is one ``register(...)`` call away.  The dispatch
keys are ``"<ClassName>:<kind>"`` (most specific), then ``"<ClassName>"``, then
``"<kind>"``, so you can write a broad handler for all ``Expr`` nodes and
override just ``"Expr:binary"``.

Handlers are plain callables ``(node, *args, **kwargs)``.  Nothing about the IR
classes changes, so this works with the current ``vibeir`` dataclasses as-is.

Example::

    from ir_visitor import Visitor
    import vibeir

    v = Visitor()

    @v.register("Expr", "literal")     # one handler, two keys
    def literal(node):
        return node.value

    @v.register("Expr:binary")
    def binary(node):
        return v.visit(node.left), node.op, v.visit(node.right)

    v.visit(vibeir.literal(42))        # -> 42

Class-level registration is also supported::

    class Counter(Visitor):
        @Visitor.on("Stmt")            # note: no ``self`` parameter
        def count(node):
            return 1
"""
from __future__ import annotations

from typing import Any, Callable, Dict, Iterable, Mapping, Optional, Tuple

import vibeir  # noqa: F401  (kept explicit: this module is typed against VibeIR)

Handler = Callable[..., Any]


class Visitor:
    """Registry-based visitor over VibeIR dataclasses.

    Parameters
    ----------
    handlers:
        Optional mapping of dispatch key -> handler.  Merged into this
        instance's registry after any class-level ``@Visitor.on(...)`` handlers.
    fallback:
        Optional callable ``(node, *args, **kwargs)`` used when no key matches.
        Leave it out to use :meth:`fallback` (or a subclass override).
    """

    # Populated by @Visitor.on(...) during subclass creation; every subclass
    # gets its own copy so registrations never leak into sibling visitors.
    _class_handlers: Dict[str, Handler] = {}

    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        merged: Dict[str, Handler] = {}
        for base in reversed(cls.__mro__[1:]):
            merged.update(getattr(base, "_class_handlers", {}))
        for value in vars(cls).values():
            keys = getattr(value, "_visitor_keys", None)
            if keys:
                for key in keys:
                    merged[key] = value
        cls._class_handlers = merged

    def __init__(self,
                 handlers: Optional[Mapping[str, Handler]] = None,
                 fallback: Optional[Handler] = None) -> None:
        self.handlers: Dict[str, Handler] = dict(type(self)._class_handlers)
        if handlers:
            self.update(handlers)
        if fallback is not None:
            # Instance hook; deliberately only set when supplied so a subclass
            # override of fallback() is not shadowed by None.
            self.fallback = fallback  # type: ignore[assignment]

    # -- registration --------------------------------------------------------

    @staticmethod
    def on(*keys: str) -> Callable[[Handler], Handler]:
        """Class decorator: register an unbound function under one or more keys.

        Handlers declared this way take ``(node, *args, **kwargs)`` — no
        ``self`` — because they are stored as plain functions.  Use
        :meth:`register` for instance-level decorators.
        """
        def decorate(fn: Handler) -> Handler:
            setattr(fn, "_visitor_keys", tuple(keys))
            return fn
        return decorate

    # Friendly alias for @Visitor.on(...).
    handles = on

    def register(self, key: Any, handler: Optional[Handler] = None) -> Handler:
        """Register ``handler`` under ``key``; usable as a decorator.

        ``key`` may be a string or an iterable of strings.  If ``handler`` is
        omitted, a decorator is returned::

            @v.register("Expr:call")
            def on_call(node): ...
        """
        keys: Tuple[str, ...] = ((key,) if isinstance(key, str)
                                 else tuple(key))

        def decorate(fn: Handler) -> Handler:
            for single_key in keys:
                self.handlers[single_key] = fn
            return fn

        if handler is not None:
            return decorate(handler)
        return decorate

    def update(self, handlers: Mapping[str, Handler]) -> "Visitor":
        """Merge a mapping of handlers into this visitor (returns ``self``)."""
        self.handlers.update(handlers)
        return self

    def unregister(self, *keys: str) -> None:
        """Remove dispatch keys (useful when swapping in stubs for real code)."""
        for key in keys:
            self.handlers.pop(key, None)

    # -- dispatch ------------------------------------------------------------

    def keys_for(self, node: Any) -> Tuple[str, ...]:
        """Ordered lookup keys for ``node``, most specific first."""
        class_name = type(node).__name__
        kind = getattr(node, "kind", None)
        keys: list = []
        if kind:
            keys.append(f"{class_name}:{kind}")
        keys.append(class_name)
        if kind:
            keys.append(str(kind))
        return tuple(keys)

    def fallback(self, node: Any, *args: Any, **kwargs: Any) -> Any:
        """Hook for unhandled nodes.  Override in a subclass or pass ``fallback``.

        The default raises an informative ``NotImplementedError`` so a missing
        handler is never mistaken for a successful no-op.
        """
        keys = self.keys_for(node)
        tried = ", ".join(keys)
        raise NotImplementedError(
            f"No handler for {type(node).__name__} "
            f"(kind={getattr(node, 'kind', None)!r}); tried keys: {tried}. "
            "Register one with visitor.register(...) or provide a fallback."
        )

    def visit(self, node: Any, *args: Any, **kwargs: Any) -> Any:
        """Dispatch ``node`` to the first matching registered handler.

        Extra arguments are forwarded unchanged.  If nothing matches,
        :meth:`fallback` is called with the same arguments.
        """
        for key in self.keys_for(node):
            handler = self.handlers.get(key)
            if handler is not None:
                return handler(node, *args, **kwargs)
        return self.fallback(node, *args, **kwargs)

    def visit_all(self, nodes: Iterable[Any], *args: Any, **kwargs: Any) -> list:
        """Convenience: visit every node in ``nodes``, keeping order."""
        return [self.visit(node, *args, **kwargs) for node in nodes]
