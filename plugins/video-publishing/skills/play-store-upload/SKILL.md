---
name: play-store-upload
description: "Set up keyless uploads of an Android app from GitHub Actions to Google Play internal testing: a version tag builds a signed bundle and stages a draft release, using workload identity federation instead of a stored service-account key. Includes a workflow template and the least-privilege setup. Use when asked to automate Play Store uploads, wire a repo to Google Play, or remove a Play service-account JSON key."
---

# Play Store upload

Goal: push a tag, and a signed bundle appears as a **draft** on Google Play's internal testing track. No long-lived Google key exists anywhere, and nothing reaches the public until a person presses release.

## Why keyless

The usual setup stores a service-account JSON key as a repository secret. It never expires, and it works from anywhere if it leaks. With workload identity federation, GitHub proves which repository is running, and Google issues a short-lived credential for that run only.

## Who does what

| Owner only | Operator, with a yes for each step |
|---|---|
| Sign in, passkeys, Play declarations | Fill in forms up to the final button |
| Create the app entry | Prepare the federation settings |
| Create the keystore, type in secret values | Write the workflow, by pull request |
| First upload, by hand | Watch the run and verify the draft |
| Any production release | — |

Never ask to see a secret value. Give the owner the names; they enter the values.

## Set up once per organization

1. A Google Cloud project with the **Google Play Android Developer API** enabled.
2. A service account for uploading. **No Cloud roles and no keys.**
3. In Play Console, invite that account with the narrowest access: view app information, and release to testing tracks. **Not** production.
4. A workload identity pool with a GitHub provider:
   - Issuer: `https://token.actions.githubusercontent.com`
   - Mapping: `google.subject=assertion.sub`, `attribute.repository=assertion.repository`
   - Condition: `assertion.repository_owner == '<your-org>'`

**Don't skip the condition.** Every GitHub repository in the world uses that same issuer. Without it, the only thing between a stranger's workflow and your uploader is the grant below.

## Per app

1. **The source is in GitHub first.** An app whose only copy is in a temporary workspace is one timeout away from gone.
2. **Create the app in Play Console.** The first upload locks the package name for good. The owner ticks the declarations and presses Create.
3. **Grant this one repository.** On the service account, give *Workload Identity User* to the principals whose `attribute.repository` is `<org>/<repo>`. One grant per repository, never the whole pool.
4. **Read the grant back.** Open the service account's principals and check that the repository name is exact.
5. **Signing.** The owner creates the upload keystore, stores a backup safely, and adds four repository secrets: `UPLOAD_KEYSTORE` (base64), `UPLOAD_KEYSTORE_PASSWORD`, `UPLOAD_KEY_ALIAS`, `UPLOAD_KEY_PASSWORD`. The Gradle release config reads the environment variables named in the template.
6. **Workflow.** Copy [`assets/play-internal.yml`](assets/play-internal.yml) to `.github/workflows/`, replace each `<...>`, adjust the Gradle task and bundle path to your module and flavour, and open a pull request.
7. **The first upload is by hand.** The upload action needs an app that already has a release, so the owner uploads the first signed bundle in Play Console.
8. **Prove it.** Raise the version code, push a tag, watch the run, then **look at the draft in Play Console**. A green run isn't a release.

The template hasn't been run against a live Play account from this repository; treat your first tag as the test. Action versions were current in December 2026. Check them, and pin each to a full commit SHA: these actions handle your signing key.

## Protect the tag

Anyone who can push a `v*` tag can stage a build. Add a tag protection rule. For stricter control, put the job in a GitHub environment that needs a reviewer.

## When it fails

| Symptom | Usual cause |
|---|---|
| Auth step: no identity token | `id-token: write` is missing, or checkout runs after auth |
| Permission denied when impersonating | The grant names another repository. Check spelling and capitals |
| Caller doesn't have permission | The service account wasn't invited in **Play Console**; Cloud access isn't enough |
| Package not found | No manual first upload yet, or the package name is wrong |
| Version code already used | Raise it. Play never accepts the same one twice, even from a deleted draft |
| Signed with the wrong key | The keystore isn't the registered upload key |
| Play Console offers to sign you up | Wrong Google account. Don't create another developer account |

## Report

Mark every step **verified** (you saw the result), **staged** (waiting on the owner) or **blocked** (with the reason). "Configured" isn't one of the options.
