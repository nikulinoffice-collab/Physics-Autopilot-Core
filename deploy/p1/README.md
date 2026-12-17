# Phone-only P1 qualification bootstrap (not production)

No cloud account is created or paid resource provisioned by this repository.
Owner must provision an eligible Always Free Ubuntu Linux VM, verify actual
account/billing/shape/region status and SSH key authentication from phone.
OCI A1 candidate: at most 2 OCPU / 12 GB across free tenancy; verify live
console eligibility, home region availability, storage totals and no paid
resources before continuing. No trial-credit dependency, no paid upgrade.
Oracle reference: https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm

1. From phone browser create free-only instance (if capacity exists). Use
   a phone-generated SSH public key; keep private key on phone, never in chat.
   Restrict SSH ingress to owner's current IP if practical; no database,
   Docker socket, app or media ports exposed. Confirm server fingerprint.
2. Connect with SSH client. Verify account and host are Ubuntu 24.04, CPU,
   memory, disk, free-only resource eligibility. Install git, Docker and
   PostgreSQL using official Ubuntu packages; Docker access is root-equivalent,
   restrict it to trusted owner only. Do not copy production credentials.
3. Clone the public repository and checkout an explicitly reviewed commit.
   Run python3 scripts/verify_architecture.py and the offline test suite.
   A full lock and vulnerability/license clearance are still required before
   any production deployment.
4. Build a local candidate image using docker pull ubuntu:24.04, record its
   RepoDigest, then docker build --build-arg BASE_IMAGE=ubuntu@sha256:... -f
   deploy/p1/Dockerfile -t pa-p1:probe . . Record actual image ID with docker
   image inspect. Run bash deploy/p1/run-reference.sh IMAGE_ID NEW_PRIVATE_DIR.
   This is qualification only, no production or publishing.
5. For PostgreSQL use a separate restricted database and Unix socket/peer
   authentication or local protected credentials. Never expose port 5432.
   Use qualification/p1/store_reference.py only with an explicitly configured
   disposable qualification database and private artifact directory.
6. View reference.mp4 over authenticated SFTP from phone. No upload to YouTube.
   Record CPU, memory, wall time, disk, dependency inventory and exact digests.

Rollback: keep previous reviewed source commit and local image ID. Candidate
images do not replace a running service. Stop candidate container and restore
previous source/image; preserve evidence and database. Do not remove persistent
volumes. For future schema upgrades require backup and tested migration/restore.
SSH account/key revocation is manual at this phase; no public dashboard or
Telegram control yet. Invalid-user/revocation tests on actual VM remain held.

R13/R14/R20/R21 require real owner/account/VM evidence. The runbook and CI
are not proof of successful phone deployment, verified cloud eligibility,
or production secret management. No autonomous service enabled.


## Owner CLI (qualification only)

Use a private state directory, e.g. $HOME/.pa-p1 (mode 0700). The example
free-plan.example.json intentionally fails validation. Copy to free-plan.json
in that private directory (mode 0600); populate only after reviewing actual
OCI billing, allocation, Always Free eligibility and retained local evidence.
Save the actual local evidence as resource-evidence (mode 0600) in that directory. Provide its SHA-256, issue/expiry epoch seconds (max 24h).
This is an owner attestation, NOT automatic provider verification.

On the phone SSH terminal, from a clean checkout of the reviewed commit:
    docker pull ubuntu:24.04
    BASE=$(docker image inspect --format '{{index .RepoDigests 0}}' ubuntu:24.04)
    COMMIT=$(git rev-parse HEAD)
    git archive --format=tar "$COMMIT" | docker build --build-arg BASE_IMAGE="$BASE" --build-arg SOURCE_COMMIT="$COMMIT" -f deploy/p1/Dockerfile -t pa-p1:probe -
    IMAGE=$(docker image inspect --format '{{.Id}}' pa-p1:probe)
    python3 deploy/p1/admin.py --state "$HOME/.pa-p1" activate "$COMMIT" "$IMAGE"
    python3 deploy/p1/admin.py --state "$HOME/.pa-p1" reference "$HOME/pa-reference-01"
    python3 deploy/p1/admin.py --state "$HOME/.pa-p1" status

The local CLI rejects root, unverified/expired/paid plans, dirty source, and
image/source mismatch, local evidence hash mismatch and failed container health check. Pause prevents new wrapper invocations after an
in-flight invocation finishes. Rollback selects a previous verified local
candidate only after the owner has checked out its commit and is paused;
it never changes database or deletes artifacts. This is not a fully deployed
service or production recovery. SSH and Unix ownership are the access boundary;
actual invalid-key/revocation testing on the target VM is still required.
