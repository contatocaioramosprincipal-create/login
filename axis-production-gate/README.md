# Axis Production Gate V1

Scope: Axis social posts. This is a release verifier, not an image generator or a visual AI reviewer.

Deployed Worker: https://axis-production-gate.contato-caioramos-principal.workers.dev
GET /health, GET /selftest (synthetic only), POST /verify.
Deployment ID: f0ce887195424da182883591f8e5f630.

The client-side compositor must use the approved raster header whose SHA-256 is 5391ffb9e58090e8a72528371fffd58fb05f66d5b4a3cf14ff4dc67afce6db4b. The reference is in Axis Memory 1291/1295. The Python client, asset, test suite and README were packaged in axis_production_gate_v1.zip, SHA-256 c10d62974c95ec57047d629c3ff0224a0b7fe158ead0e866a563a6661269d4f1, in the delivery chat. Private keys are separate, never commit them.

Acceptance contract:
- Technical proof signed by the compositor after checking actual PNG pixels, reserved header region, approved brand asset and dimensions; binds mission, file hash and brief hash.
- Independent visual review signed with a different Ed25519 key, bound to exactly the same artifact, brief and technical proof. All seven checklist checks must be true: brief fidelity, visual quality, typography, exact copy, brand occurrences, no unrequested elements, mobile legibility. Reviewer identity and specific notes required.
- The release client must rehash actual file bytes, revalidate technical proof and review, request PASS from the external verifier, confirm the returned mission/policy/hash, and export only that verified PNG with the receipt. Deny on network error or invalid response. Never use a candidate as an approved file. Canary IDs cannot release on production endpoint.
- The Worker receives signed metadata, not the image or brief. Technical validation of pixels occurs in the trusted compositor. The server is stateless; archive the receipts and artifact locally. No patient data in the notes.

Integration status: 13 local tests passed, including missing/failed/incomplete QA, forged signature, wrong role, header and nonheader changes, changed brief, occupied header, replay, simulated remote rejection and simulated network failure. Deployment and source readback confirmed. Live HTTP not verified: environment cannot resolve hostname and web retrieval failed. Actual production release remains unhomologated. The existing axis-social-publisher has its own QA score/approved checks but does not yet consume these receipts. Do not modify production publishing until the new gate passes a real integration canary. CASALRAMOS V3 runner was inactive when queried. Separation of private keys and assignment of independent reviewer still required. No new paid subscription enabled.

## Live technical canary — 2026-12-15 BRT
Deployment 5463a2a2d521491abdf2509f94bd10e8 adds POST /canary/verify (TEST_ONLY, CANARY-TEST-ONLY mission only). Run https://github.com/contatocaioramosprincipal-create/login/actions/runs/49697857137 passed live health, selftest, invalid proof rejection and validation of the digest of an actually composed PNG (2fb6791850eae150c1e3a82bbfcab9a3cffe5b2869848bda54ecf02b8c21c4bf). The production endpoint rejected this test proof with HTTP 422. Local rehash and mutation rejection confirmed; test receipt transcribed from verified run log. Earlier urllib request was blocked with HTTP 403/1010; curl succeeded and local client was updated and retested (13/13). Package v1.1 SHA256 aa1aba59a884b14eed0db92149f08d1a822931717521021f18fab06ee27f7e1b. No commercial release, independent art reviewer, key separation in persistent services, Studio or publisher integration yet. Production publication unchanged.
