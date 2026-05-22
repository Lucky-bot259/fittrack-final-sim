from .models import AuditLog


def log_audit_event(
    *,
    actor=None,
    action,
    module,
    target=None,
    target_label="",
    target_reference="",
    message="",
    metadata=None,
):
    """Create a compact audit entry for important demo actions."""
    if actor is not None and not getattr(actor, "is_authenticated", False):
        actor = None

    if target is not None:
        target_label = target_label or str(target)
        target_pk = getattr(target, "pk", None)
        if target_pk is not None:
            target_reference = target_reference or str(target_pk)

    return AuditLog.objects.create(
        actor=actor,
        action=action,
        module=module,
        target_label=target_label,
        target_reference=str(target_reference or ""),
        message=message,
        metadata=metadata or {},
    )
