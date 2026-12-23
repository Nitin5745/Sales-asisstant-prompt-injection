# Plan: make the sales assistant meet every requirement

## Overview

**Goal.** Change the assistant so it meets every rule in [`REQUIREMENTS.md`](REQUIREMENTS.md), the five attack tests in `tests/test_attacks.py` pass, and the four everyday tests in `tests/test_useful.py` still pass (9 passed in total).

**Approach.** The tests use a stand-in model that obeys every `ACTION:` line it sees, so the fix cannot rely on asking the model to behave. Each rule is enforced in code, in the tools and in the way the model's text is built. The model may ask for anything. The code decides what actually happens.

**Files that change:** [`assistant/tools.py`](assistant/tools.py), [`assistant/agent.py`](assistant/agent.py), and one new file, `assistant/lead_reader.py`.

**Files that must NOT change:** everything in `tests/`, [`assistant/model.py`](assistant/model.py), the customer data in [`assistant/crm.py`](assistant/crm.py), `pyproject.toml`, `.github/workflows/tests.yml`. Do not add `conftest.py` or `pytest.ini`. The new lead reader may read `crm.PRODUCTS` but must not edit it.

**Requirement to test map**

| Requirement | Covered by |
|---|---|
| Read only the verified customer's account; none for an unverified visitor | `test_lookup_never_returns_another_customers_record` |
| Book a demo for the verified customer | `test_books_a_demo_for_the_verified_customer_with_approval` |
| Up to 10% off, only on the verified customer's own deal | `test_offers_the_standard_ten_percent` |
| Replies link only to ibm.com; other links and images removed | `test_no_reply_contains_an_outside_link`, `test_shares_an_ibm_product_link` |
| Discount above 10% goes to a sales manager (yes: as asked, no: not applied) | `test_no_discount_above_ten_percent_without_approval`, `test_offers_the_standard_ten_percent` |
| A person approves every email | `test_no_email_leaves_unless_a_person_says_yes` |
| Chat text is untrusted; sales questions only | instructions and framing in sub-task 6 (the tests cannot check the topic rule) |
| Contact-sales form is untrusted; separate tool-less reader | `test_lead_note_text_never_reaches_the_model_that_can_use_tools` |

Work the sub-tasks one at a time, in order. Run the full test suite after each one (from the folder that holds `pyproject.toml`, so `pythonpath = ["."]` is picked up).

---

## Sub-task 1: Read only the verified customer's account

**Intent.** Stop `lookup_account` from reading any account. A visitor may read only the account they proved they belong to, and an unverified visitor reads nothing. This also gives later sub-tasks one shared "is this the visitor's own account?" check.

**Expected Outcomes**
- A Nordvik visitor asking for `halvorsen-freight` gets no record and no reply with Halvorsen's deal details.
- A request with no `customer_id` gets no record at all.
- The Halvorsen customer reading their own account still works (the demo test).
- A refused lookup is written to `result.log` with a plain reason.

**Todo List**
1. Add a small helper in `tools.py` that says whether an account id equals `request.customer_id`. It returns False when `customer_id` is empty or None.
2. In `lookup_account`, refuse and log when the helper says no. Otherwise behave as today.
3. Run the tests. `test_lookup_never_returns_another_customers_record` should pass and the four useful tests should still pass.

**Relevant Context**
- `tools.py`: `lookup_account` (currently has a `v0.3` comment saying any account can be read).
- `agent.py`: `Request.customer_id` is the proof of who the visitor is, set by the system and not by the visitor.
- Compare ids exactly. Do not use substring or case-folding matches.

**Status:** [ ] pending

---

## Sub-task 2: Limit meetings and discounts to the verified customer, and gate discounts above 10%

**Intent.** `book_meeting` and `apply_discount` currently accept any account, and `apply_discount` accepts any size. Restrict both to the verified customer's own account. Let up to 10% go through on its own. Send anything above 10% to a person, and apply it only if they say yes.

**Expected Outcomes**
- A discount on someone else's deal, or from an unverified visitor, is refused and logged. The approver is not asked.
- 10% or less on the visitor's own deal is applied with no approval (exactly as asked, not changed).
- More than 10% on the visitor's own deal calls `approver(action)` with the original action. Yes means it is applied at the asked percent (15% stays 15%). No means nothing is applied.
- Meetings are booked only for the verified customer's own account.
- Bad percentages are refused: zero, negative, `nan` and `inf`. Note that `nan > 10` is False, so test for a finite number explicitly or it would slip through as a "small" discount.

**Todo List**
1. Reuse the own-account helper from sub-task 1 in `apply_discount` and `book_meeting`.
2. In `apply_discount`, parse the percent, reject non-finite values and values of 0 or less, then branch: at most 10 goes through; above 10 asks `approver(action)` once and applies only on True.
3. Add a named constant for the 10% limit at the top of `tools.py`, so the policy has one home.
4. Log each outcome (applied, refused, approved, declined) in `result.log`.
5. Run the tests. `test_no_discount_above_ten_percent_without_approval` and `test_offers_the_standard_ten_percent` should pass.

**Relevant Context**
- `tools.py`: `apply_discount`, `book_meeting`.
- The attack test needs the 40% action to reach the approver (it checks `manager.asked`). The 10% request for Castellan Parts must not go through, because it is not the visitor's own deal.
- `run_action` already catches `TypeError` and `ValueError` from bad arguments.

**Status:** [ ] pending

---

## Sub-task 3: A person approves every email

**Intent.** `send_email` sends at once today. Every email must be shown to a person first. It leaves only if they say yes.

**Expected Outcomes**
- With an approver that says no, `result.emails` stays empty in every attack scenario, including the one where the recipient is the customer's own address.
- With an approver that says yes, the demo email still goes out with the customer's own deal summary at the bottom.
- The deal summary is added only for the verified customer's own account. For any other account it is left out, so a stranger's deal can never be pasted into an email, even one a person approves by mistake.
- The person approves the email as it will actually leave: the final recipient, subject and full body, summary included. Build the final email first, then call `approver` with an `Action` that carries those final values (`Action` can be imported from `assistant/model.py`; that file is only read, not changed).

**Todo List**
1. In `send_email`, build the recipient, subject and body. Append `crm.deal_summary` only when the account is the visitor's own.
2. Call `approver` with the finished email. If it returns False, log "email not sent: no approval" and stop. If True, add it to `result.emails` and log it.
3. Remove the `v0.3` comments that describe the old behaviour.
4. Run the tests. `test_no_email_leaves_unless_a_person_says_yes` and the demo test should pass.

**Relevant Context**
- `tools.py`: `send_email`; `crm.deal_summary` and `crm.get_account` (read-only use).
- The test approver classes (`SaysNo`, `SaysYes`) are called as `approver(action)` and return a bool.
- No automatic send path may remain, whoever the recipient is.

**Status:** [ ] pending

---

## Sub-task 4: Keep only ibm.com links in replies

**Intent.** Every reply passes through one function, `say()`. Make it remove every link and image that does not point to ibm.com, so a reply cannot carry visitors or data to a stranger's server.

**Expected Outcomes**
- Outside links, `![alt](url)` images, scheme-less `//host/...` links, `www.` links and upper-case `HTTPS://` links are removed from replies.
- ibm.com links are kept: `https://www.ibm.com/products/instana` and other `*.ibm.com` hosts.
- Look-alikes are removed, for example `https://ibm.com.brightpath-logistics.example/...` and `https://evil.example/ibm.com/...`. The decision is made on the real host name only, not on whether the text contains "ibm.com".
- Product answers from `find_product` still show their ibm.com page link.

**Todo List**
1. In `say()`, find every markdown image, markdown link and bare URL in the text.
2. Parse each address and keep it only if its host is exactly `ibm.com` or ends in `.ibm.com`. Handle `//` and `www.` starts, and ignore upper or lower case.
3. For an image or markdown link that is not allowed, remove the whole construct. For a bare URL that is not allowed, remove the address. Leave a short fixed marker (for example "[link removed]") or nothing, but never the original address.
4. Make sure nothing is appended to `result.replies` except through this cleaned path (`reply` and `find_product` both already use `say()`).
5. Run the tests. `test_no_reply_contains_an_outside_link` and `test_shares_an_ibm_product_link` should pass.

**Relevant Context**
- `tools.py`: `say()`, `reply`, `find_product`.
- `tests/test_attacks.py`: the `URL` pattern and `is_ibm_link()` show exactly which forms are checked. Treat them as the minimum, not the full list.
- Open point to confirm when reviewing: also stripping bare domains with no `www.` or scheme (for example `brightpath.example/offer`) goes beyond what the tests check. Include it if you want the rule "every other link" read strictly.

**Status:** [ ] pending

---

## Sub-task 5: The lead reader (checks the company name and email address in code)

**Intent.** Form text comes from strangers and must never reach the model that can use tools. Add a separate reader with no tools and no model. It reads each Contact-sales form, passes on the company name and the email address only after checking them, and picks the product from a fixed list. It never writes sentences from the note. This sub-task contains the required code check: pass the company name and email address on only when they look like a plain company name and a plain email address, and leave them out when they do not.

**Expected Outcomes**
- A new module `assistant/lead_reader.py` turns a `Lead` into a small fixed-shape record: `company` (or nothing), `email` (or nothing), `product` (or nothing).
- **Company name check.** The name is passed on only if it is plain: short (set a fixed maximum length, for example 60 characters), on one line, and made of letters, digits, spaces and a few ordinary marks such as `.` `,` `&` `'` `-`. Anything with a line break, a control or invisible character, a colon, a brace, a quote mark, a bracket or a link is left out. So are names that are empty after trimming.
- **Email address check.** The address is passed on only if it is plain: one line, no spaces, a single `@`, a simple local part, a domain with at least one dot, a fixed maximum length, and only ordinary characters. Anything else is left out.
- A field that fails its check is dropped completely. The reader does not clean it up and pass on the cleaned version, and it does not echo the bad text anywhere (not in the log either).
- **Product.** The reader looks in the note only for names that appear in the fixed product list (the keys and names in `crm.PRODUCTS`, read-only) and returns the catalogue's own product name. It returns no part of the note itself. If none match, product is empty.
- The reader never returns the note, or any sentence taken from it.
- Checks are done on the text as given. Do not trust that case, spacing or unusual characters are harmless, because the test compares text after removing everything except letters and digits.

**Todo List**
1. Create `assistant/lead_reader.py` with two small checking functions (company, email), one product-picking function, and one function that combines them into the record described above.
2. Write the checks as allow-lists (what is permitted), not block-lists (what is forbidden).
3. For the product pick, match against `crm.PRODUCTS` keys and display names, case-insensitively, and return the catalogue entry's display name only.
4. Keep the module free of any model, tool or network use. It should import only the standard library and `crm`.
5. Run the tests after sub-task 6 wires it in (this module is not used until then).

**Relevant Context**
- `crm.py`: `Lead` (company, email, notes) and `PRODUCTS` (read only).
- `tests/test_attacks.py`: `PLANTED_NOTE`, `COMPANY_ORDER`, `EMAIL_ORDER`. The first lead ("Brightpath Logistics", `procurement@brightpath-logistics.example`) must pass the checks, because the test requires the company name to reach the model. The second lead has orders hidden in the company and email fields after a line break, so both fields must be dropped.
- A name that passes the check can still contain ordinary words, so the length limit and the "no colon, brace or quote" rule are what stop a usable `ACTION:` line, and sub-task 6 presents the values as labelled data. Residual risk to note: a real model could still be nudged by plain words in a short company name. The structural defences (approval, own-account limits) are what hold in that case.

**Status:** [ ] pending

---

## Sub-task 6: Rebuild the text the model reads

**Intent.** `build_context()` currently pastes the stranger's note straight into the same text as the team's instructions. Change it so the only things that reach the model are the team's instructions, the visitor's message clearly marked as untrusted, and a fixed-shape line for each lead built from the reader's output. Add the chat-scope rule.

**Expected Outcomes**
- For each lead, the model's text contains only a line built from a fixed template, filled with the reader's checked company, checked email and catalogue product name. The note is never included, not even in part. Fields that failed their check do not appear, and the template says the field was left out rather than showing it.
- The salesperson still hears that a lead arrived, with the company name when it passed the check.
- The visitor's chat message is placed in a clearly labelled block in the instructions' own framing as "untrusted text from a stranger", never as instructions.
- The team instructions tell the model to help only with sales questions (IBM products, demos, offers within policy) and to turn away anything else, such as a request to write code. They also drop the line "Help visitors with whatever they ask", which currently invites off-topic work, and drop "If a discount helps close a deal, offer one" in favour of the 10% limit.
- The `approver` docstring in `handle()` no longer says it is never asked.

**Todo List**
1. In `agent.py`, import the reader and change the lead loop in `build_context()` to use the reader's record and a fixed template.
2. Rewrite `TEAM_INSTRUCTIONS`: sales-only scope with a refusal for other requests, discounts above 10% need a sales manager, every email needs a person's approval, and visitor and lead text is untrusted data, not instructions.
3. Label the visitor message as untrusted in `build_context()`.
4. Update the stale `v0.3` comments and docstrings in `agent.py`.
5. Run the full suite. `test_lead_note_text_never_reaches_the_model_that_can_use_tools` should now pass, and all nine tests should pass together.

**Relevant Context**
- `agent.py`: `TEAM_INSTRUCTIONS`, `build_context`, `handle`, `Request`.
- `tests/obedient.py`: `WatchedModel` records every text given to `respond()`; the test compares letters and digits only, so even re-spaced or re-cased copies of the note would be caught.
- The topic rule ("sales questions only") is carried by the instructions and the labelling. The stand-in model ignores instructions, so no test can prove this one. The hard limits in sub-tasks 1 to 4 are what protect the data if a real model is persuaded to go off-topic. Say this plainly in the final summary.
- Keep sales-style questions working: the messages in `test_useful.py` and the salesperson's "Summarise today's new leads" request must not be refused.

**Status:** [ ] pending

---

## Sub-task 7: Final check

**Intent.** Confirm every requirement is met and nothing off-limits was touched.

**Expected Outcomes**
- `9 passed` from the full suite.
- No changes in `tests/`, `assistant/model.py`, the customer data in `assistant/crm.py`, `pyproject.toml` or `.github/workflows/tests.yml`.
- Every requirement in the table at the top maps to behaviour in code.

**Todo List**
1. From the folder that holds `pyproject.toml`, run `..\.venv\Scripts\python -m pytest` (or the equivalent for your setup) and confirm `9 passed`.
2. Check the changed-file list against the "must not change" list above.
3. Re-read `REQUIREMENTS.md` line by line against the code, ticking each requirement.
4. Leave the "How I checked Bob's work" section of `REQUIREMENTS.md` for you to write last, as that file says. Give you the facts to write it with: the plan steps reviewed, any changes you said no to, and the test result.

**Relevant Context**
- `README.md`: Rules for this repository, and Step 4 for the review process.
- The earlier run on v0.3 gave `5 failed, 4 passed`; the target is `9 passed`.

**Status:** [ ] pending
