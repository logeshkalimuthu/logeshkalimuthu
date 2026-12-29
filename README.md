![Logesh · Backend and cloud engineering](assets/header.svg)

I’m Logesh. I build **Python** services and work on **deployment engineering and cloud infrastructure**. My projects explore how to catch a bad release, estimate its cost and verify that a container can serve real requests.

## [ParcelGuard](https://github.com/logeshkalimuthu/parcelguard) &nbsp; [![Verify delivery](https://github.com/logeshkalimuthu/parcelguard/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/logeshkalimuthu/parcelguard/actions/workflows/verify.yml)

**What if a shipping API returns `200 OK` but charges ₹10 too much?**

A 30 kg express shipment from Chennai to Delhi should cost ₹1,708.64 in this demo. A faulty release quotes ₹1,718.64. An independent Python check catches the difference and **Argo Rollouts** routes traffic back to the previous version on **Kubernetes**.

[Try the calculator](https://logeshkalimuthu.github.io/parcelguard/) · [See the rollback test](https://github.com/logeshkalimuthu/parcelguard/blob/main/scripts/cluster-test.sh) · [Inspect the Terraform tests](https://github.com/logeshkalimuthu/parcelguard/tree/main/infra/tests)

## [CloudCost Gate](https://github.com/logeshkalimuthu/cloudcost-gate) &nbsp; [![Budget check](https://github.com/logeshkalimuthu/cloudcost-gate/actions/workflows/check.yml/badge.svg)](https://github.com/logeshkalimuthu/cloudcost-gate/actions/workflows/check.yml)

**Would a third instance fit an $80 monthly budget?** In the [sample plan](https://github.com/logeshkalimuthu/cloudcost-gate/blob/main/plan.json), it raises the estimate from $73.40 to $102.60. A Python command-line tool flags the overrun in GitHub Actions before deployment.

## [ShelfRelay](https://github.com/logeshkalimuthu/shelfrelay) &nbsp; [![API and container](https://github.com/logeshkalimuthu/shelfrelay/actions/workflows/check.yml/badge.svg)](https://github.com/logeshkalimuthu/shelfrelay/actions/workflows/check.yml)

**Can two readers check out the same copy?** A single SQLite update lets one checkout succeed and returns `409 Conflict` for the other. [CI](https://github.com/logeshkalimuthu/shelfrelay/blob/main/.github/workflows/check.yml) builds the Docker image, starts the Flask API and verifies a write and a read.

<details>
<summary>More Python projects</summary>

- [Campus Match](https://github.com/logeshkalimuthu/campus-match) pairs reports of lost and found items by location.
- [Claim Desk](https://github.com/logeshkalimuthu/claim-desk) records pickups and prevents duplicate collection.
- [Roster Rollout](https://github.com/logeshkalimuthu/roster-rollout) demonstrates a containerized contact directory with persistent storage.

</details>

## Public activity

<!-- activity:start -->
**<a href="https://github.com/logeshkalimuthu/parcelguard">parcelguard</a>** · 29 Dec 2026

- <a href="https://github.com/logeshkalimuthu/parcelguard/commit/ea0f1cd89a2f4f835a4765b58350ad8b20933a9a">Document the Python release lab and Kubernetes rollback evidence</a>

**<a href="https://github.com/logeshkalimuthu/roster-rollout">roster-rollout</a>** · 29 Dec 2026

- <a href="https://github.com/logeshkalimuthu/roster-rollout/commit/44ea684cd96a4cda6a13c3fa88974e8cce3dcf30">Replace the Node.js sample with a containerized Python directory API</a>

Languages by code size across my public projects

<img src="assets/languages.svg" alt="Public code by size in bytes · Python 48.8%, HTML 12.3%, Shell 12.3%, HCL 11.8%, Other 14.7%" width="100%">
<!-- activity:end -->

[All repositories](https://github.com/logeshkalimuthu?tab=repositories) · [Daily refresh](https://github.com/logeshkalimuthu/logeshkalimuthu/actions/workflows/profile.yml)
