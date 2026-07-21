# PMO Status (v0.2)

Synthetic example. All names, clients and products are fictional.

## Health
Green. Legacy code transfers are complete and email generation times are significantly reduced, though some API deployment issues are being investigated.

## Narrative
The team completed legacy code transfers and added indexes that reduced email generation time from hours to roughly 36 minutes. Progress continues on consolidating Platform Analytics services and updating the build selector to support one-click promotions and rollbacks. Deployment of the DocsService API and ModelHub resources hit infrastructure misconfigurations and cloud region limitations that are currently being addressed.

## Decisions
- Implement the getUser change as a new action rather than modifying the existing endpoint.
- Use a self-signed certificate scoped to connection encryption for the encryption queue.
- Defer enforcing purchase checks for country profiles to keep future bundling flexible.
- Auto-attach a real team to all newly created demo accounts.
- Retire the legacy media library feature, now replaced by DAM.
- Make the task link a required field in the build selector.
- Rename the 'dev 02' subscription to 'dev-modelhub'.
- Rename 'middleware service' to 'chatbot service'.
- Target late 2026 or early 2027 to replace the search bar with Assistant input.
- Confirm Playwright as the standard browser testing tool.

## Open Actions
- Send memory-check URL to Sam for documentation (Owner: Karol Nowak, Due: TBD)
- Redeploy social media icon fix and resolve subdomain conflict (Owner: Sam Chen, Due: TBD)
- Follow up with Northbay on integration preferences (Owner: Karol Nowak, Due: TBD)
- Review country profile design proposals (Owner: Dan Brooks, Due: TBD)
- Create demo team auto-attach task and assign to Alex (Owner: Sam Chen, Due: TBD)
- Retire the legacy media library feature (Owner: Marek Kowalski, Due: TBD)
- Draft support ticket for cloud ModelHub API access in the blocked region (Owner: Omar Haddad, Due: TBD)
- Create prod cloud subscription and share run instructions (Owner: Sam Chen, Due: TBD)
- Rename middleware service references to chatbotService (Owner: Omar Haddad, Due: TBD)
- Investigate SQL MI naming discrepancy (mn vs. main) (Owner: Karol Nowak, Due: TBD)
- Review the Harbor domain 'Create Account' button with Marek's fix (Owner: Alex Rivera, Due: TBD)
- Deploy Nginx for Platform Analytics on Monday morning (Owner: Karol Nowak, Due: 2026-07-06)
- Test the updated build selector (Owner: Team, Due: 2026-07-02)
- Test the Redux store refactor and merge on Monday (Owner: Alex Rivera, Due: 2026-07-06)

## Risks
- **Technical**: Subdomain conflict in the build selector is preventing fixes from deploying correctly. (Impact: Medium)
- **Security**: Country profiles lack purchase enforcement and are reachable via direct URL guessing. (Impact: Medium)
- **Operational**: Builds are being left in limbo and tasks closed without a proper release deployment. (Impact: Medium)
- **Technical**: ModelHub resource cannot be deployed in the target region due to an unavailable cloud API version. (Impact: High)
- **Technical**: DocsService API deployment required disabling SCM, leaving it insecure due to a likely Terraform misconfiguration. (Impact: High)
- **Technical**: Feature flag 'no new account creation' fails to hide the 'Create an Account' button on the Harbor domain. (Impact: Medium)

## Dependencies
- Pending client feedback on Northbay integration options.
- Cloud provider unblocking the target region for ModelHub resource creation.
- Sam's return from holiday to clarify the language selector ticket.

## Audit Footer
Source meetings: a1b2c3d4-0002-4a1a-9c2b-000000000002, a1b2c3d4-0003-4a1a-9c2b-000000000003, a1b2c3d4-0004-4a1a-9c2b-000000000004
Generated: 2026-07-03T16:37:17Z
Reviewed by: Alex Rivera
Audience: internal
Records: 47 included, withheld above tier: 0
