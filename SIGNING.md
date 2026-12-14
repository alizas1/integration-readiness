# Checking a TrailCheck file's signature

TrailCheck signs every report and fix file when it's saved. A signature shows the file is the one TrailCheck made for that job, and that it hasn't changed since.

1. Download the file and its signature: `GET /jobs/<Job ID>/report` and `GET /jobs/<Job ID>/report.sig` (for a fix file, `/fix` and `/fix.sig`). Save them as `report.md` and `report.md.sig`.
2. Save TrailCheck's public key below as `trailcheck-signing-key.pem`.
3. Build the statement the signature covers, with your job's ID in place of `<Job ID>`:

   `printf 'trailcheck-signature-v1\njob: %s\nfile: report.md\nsha256: %s\n' "<Job ID>" "$(shasum -a 256 report.md | cut -d' ' -f1)" > statement.txt`

   On Linux, use `sha256sum` in place of `shasum -a 256`. For a fix file, use `fix.md` in place of `report.md` everywhere.
4. Run: `openssl dgst -sha256 -verify trailcheck-signing-key.pem -signature report.md.sig statement.txt`

It prints `Verified OK` when the file is unchanged and the job ID is the right one. If even one character was changed or the job ID is wrong, it prints an error instead, such as `Verification failure` or `Error Verifying Data`, depending on your version of `openssl`.

## Public key

(ECDSA P-256 with SHA-256)

```
-----BEGIN PUBLIC KEY-----
MFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAEi6Ofz/Y/oTW29a2dF7vq1ZNOs9Th
Humd1NQzIJPQMEZ9+bIWBvp+zG27g/6x2fAZGQkawZ5y86SRgt/8/ZLgkg==
-----END PUBLIC KEY-----
```

## The signature list

Each signature is also added to a list kept on Google Cloud, and the list is locked: nobody at TrailCheck can change or delete an entry until a year after it was added. An entry has the job ID, the file name, the file's SHA-256, the signature, the number of the key version that signed it, and the time. Contact us at info@trailcheck.dev to check a file against the list.

## When the key changes

The key is replaced once a year. The new key will be published here, and files signed with an earlier key can still be checked with that key.
