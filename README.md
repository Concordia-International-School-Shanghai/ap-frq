# AP FRQ

Standalone AP Computer Science A free-response practice, with a matching offline copy.

Open the hosted app at https://concordia-international-school-shanghai.github.io/ap-frq/.
Choose **Download offline app (ZIP)**, extract the ZIP, then open `ap-frq.html` in a browser.
The offline app works without a network connection. The ZIP contains the app, not your progress.

## Keep your work

The hosted and downloaded copies do not synchronize. Before switching copies or updating:

1. Use Save Progress or Export Evidence, even when your work is unfinished.
2. Confirm the file downloaded and keep the complete backup.
3. Open the intended copy with the same student ID, then use Load Progress.
4. Check your code, written responses and planning table before continuing.

Use one active working tab. Browser storage is a recovery copy and may be unavailable or cleared.
Do not clear storage to update. A version or origin change can hide older browser drafts; this app
performs no automatic migration. Keep older app copies until transfer is verified. Older FRQ apps
may skip questions they do not contain, including Gym, so their round trips are not lossless.

Feedback and model comparison are voluntary. The external-AI prompt contains the full model and
requests diagnostic feedback without replacement code. The app does not run Java or call an AI service.
GymMembership remains one paper assignment checked with the supplied key or teacher feedback.

## Release files

`index.html` and the `ap-frq.html` inside `ap-frq-offline.zip` must be byte-identical.
`release.json` and `SHA256SUMS.txt` record exact identities. Verify locally with:

```sh
python3 scripts/verify-release.py --root .
```

Only `.nojekyll`, `index.html`, `ap-frq-offline.zip`, `release.json` and `SHA256SUMS.txt`
are site files. The manual Pages workflow verifies the reviewed HTML hash and uploads exactly
that allowlist. It has no push or pull-request trigger. Configure Pages to use GitHub Actions
only when publishing has been authorized, then dispatch from `main` with the reviewed HTML hash.
No source archive, teacher tool, student export or development history belongs in this repository.
