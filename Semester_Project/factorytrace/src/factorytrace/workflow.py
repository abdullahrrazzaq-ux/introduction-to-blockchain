"""Roles and the smart-contract-style state machine (weeks 7 and 10). Pure functions, no storage."""

class Rejected(Exception):
    """A request broke a rule. Nothing is appended."""

ROLE_PERMISSIONS = {
    'manufacturer': {'BATCH_CREATED', 'RECALLED'},
    'quality_officer': {'QC_APPROVED', 'QC_REJECTED', 'CERT_REVOKED', 'RECALLED'},
    'logistics': {'DISPATCHED', 'RECEIVED'},
    'auditor': set(),                      # read and verify only
}
EVENT_TYPES = set().union(*ROLE_PERMISSIONS.values())

# current state -> {event: next state}
TRANSITIONS = {
    None: {'BATCH_CREATED': 'CREATED'},
    'CREATED': {'QC_APPROVED': 'QC_APPROVED', 'QC_REJECTED': 'QC_REJECTED', 'RECALLED': 'RECALLED'},
    'QC_APPROVED': {'DISPATCHED': 'DISPATCHED', 'CERT_REVOKED': 'QC_APPROVED', 'RECALLED': 'RECALLED'},
    'DISPATCHED': {'RECEIVED': 'RECEIVED', 'CERT_REVOKED': 'DISPATCHED', 'RECALLED': 'RECALLED'},
    'RECEIVED': {'CERT_REVOKED': 'RECEIVED', 'RECALLED': 'RECALLED'},
    'RECALLED': {'CERT_REVOKED': 'RECALLED'},
    'QC_REJECTED': {},
}

def check_role(role, event_type):
    if event_type not in EVENT_TYPES: raise Rejected(f'unknown event type {event_type}')
    if event_type not in ROLE_PERMISSIONS.get(role, set()):
        raise Rejected(f'role {role} is not permitted to perform {event_type}')

def empty(): return {'state': None, 'cert_id': None, 'cert_status': None}

def step(current, action):
    """Return the new batch view after one action, or raise Rejected."""
    ev, state = action['event_type'], current['state']
    if ev not in TRANSITIONS[state]:
        raise Rejected(f"{ev} not allowed for {action['batch_id']} in state {state or 'UNREGISTERED'}")
    if ev == 'DISPATCHED' and current['cert_status'] != 'VALID':
        raise Rejected(f"cannot dispatch {action['batch_id']}: certificate is {current['cert_status']}")
    new = dict(current, state=TRANSITIONS[state][ev])
    if ev == 'QC_APPROVED':
        if not action.get('cert_id') or not action.get('document_hash'):
            raise Rejected('QC approval needs a certificate id and a report hash')
        new.update(cert_id=action['cert_id'], cert_status='VALID')
    if ev == 'CERT_REVOKED':
        if current['cert_status'] != 'VALID': raise Rejected('no valid certificate to revoke')
        if action.get('cert_id') != current['cert_id']: raise Rejected('certificate id does not match batch')
        new['cert_status'] = 'REVOKED'
    return new

def replay(actions):
    view = empty()
    for a in actions: view = step(view, a)
    return view
