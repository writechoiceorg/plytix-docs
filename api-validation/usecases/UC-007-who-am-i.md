# UC-007: Find out who the API token belongs to

Requested by: Marcos · Approved by: Marcos, 2026-12-15 · Guide target: new guide: first API call

## Goal
Check which user, account and role a token has, and look at the account's users and memberships.

## Preconditions
None.

## Steps
1. Ask who the token belongs to (`GET /-/auth-context`)
2. List the account's users (`GET /users`)
3. Open one user (`GET /users/{identifier}`)
4. List the memberships (`GET /memberships`)
5. Open one membership (`GET /memberships/{identifier}`)

## Expected end state
The auth context names the same user and account that appear in the users and memberships lists; the role is ADMIN.

## Variations worth checking
A call without a token or with a bad one (401). An id that does not exist.
