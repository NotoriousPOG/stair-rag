# Lost laptop playbook

## Report and classify

The employee files a ticket within one hour of noticing the loss. Help desk records serial number, last VPN time, and whether the disk is encrypted. A laptop with FileVault or BitLocker is Sev-2. An unencrypted laptop that may hold customer data is Sev-1.

## Contain identity

Revoke VPN, SSO, and email sessions for the user. Disable the device record in MDM. Do not wait for the employee to file a police report before revoke. If the device checks in after revoke, treat it as recovered and move to recovery.

## Recover or wipe

If MDM still sees the disk, issue a remote wipe and confirm the last check-in. If the disk never checks in, keep sessions revoked for 14 days and rotate credentials the user used on that machine. A wipe confirmation is the close condition, not the police report.
