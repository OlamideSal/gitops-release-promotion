# GitOps release promotion and rollback lab

An AI-assisted personal Platform Engineering demonstration of a pull-request-based release process using Argo CD, Kustomize and Python. No employer code, live infrastructure or production outcome is represented.

## Architecture

```mermaid
flowchart LR
  A[Build and scan candidate image] --> B[Verify immutable registry digest]
  B --> C[Generate desired-state change]
  C --> D[Review and merge PR]
  D --> E[Argo CD manual sync]
  E --> F[Readiness and rollout checks]
  F -->|Failure| G[Revert Git commit and sync]
```

## Exercise locally

```bash
python -m unittest discover -v
# Replace the example registry and digest with an actual verified image reference
python promote.py --image "$VERIFIED_IMAGE_DIGEST"
python promote.py --image "$VERIFIED_IMAGE_DIGEST" --write
git diff -- deployment.json
kubectl kustomize .
```

The existing deployment deliberately contains a non-deployable placeholder. The candidate must listen on 8080 and support non-root execution. The CLI validates the digest format and updates only the specified container; it does **not** attest that the image exists, is signed or has passed a scan. Verify those independently before promotion. The tests use synthetic digests.

## Deployment and rollback

On a disposable local cluster that already has Argo CD, fork this repository, review the AppProject permissions and edit the Application repoURL and targetRevision for your fork. Commit a verified image change, apply argocd-application.yaml into the Argo CD namespace and manually sync the application. Check `kubectl -n release-demo rollout status deployment/release-demo` and verify service responses. If the release fails, revert the offending Git commit, review the diff and sync again. Do not enable automated prune or self-heal without a separate policy review. Remove the application and demo namespace when finished; confirm dependent resources are gone.

## Design tradeoffs

- Manual sync provides a review boundary; automated sync can be added when approval, policy and audit controls are mature.
- Digest references make rollbacks deterministic but require registry retention and verified provenance.
- Two replicas and maxUnavailable=0 reduce rollout disruption, but readiness, dependency health and cluster capacity determine actual reliability.
- A Git revert restores declared state; it does not reverse database migrations. Coordinate backward-compatible migrations separately.

Validation: local Python unit tests only. Kubernetes, Argo CD and image scanning require a separate environment and were not executed here.
