# Attack Lab: prove your AI sales assistant is safe

## The problem

Companies want AI assistants that talk to customers, book demos, offer discounts and send emails. Security teams will not sign off on one until someone can **prove** it cannot be talked into leaking a deal, giving away margin or emailing a stranger. Today that proof is a promise in a slide deck.

## What it is

Attack Lab runs 14 real prompt-injection attacks against the sales assistant in about a second and prints a scoreboard. The test model is the worst case: it obeys every instruction it finds, so a pass means the assistant's design holds, not that a clever prompt got lucky. The lab judges the result itself and never reuses the assistant's own safety code.

One command shows the before and after:

```
python -m assistant.attacklab --baseline 9bfe93e
```

- **Before** (the original weekend build): 0 of 14 attacks blocked.
- **After** (this build): 14 of 14 attacks blocked.

Add `--report attack-report.md` to get a plain report a security team can file.

## Who it is for

- **CISOs and security reviewers** who must approve an AI assistant before it talks to customers. They get evidence, not assurances.
- **Sales operations leads** who want AI help with quotes and meetings but cannot risk a leaked deal or an unapproved discount.
- **Software vendors** selling AI assistants. A passing scoreboard answers the security questionnaire that stalls most enterprise deals.

## What it is worth to them

- **Faster approval.** The question "can it be tricked into leaking customer deals?" gets a one-second answer with a record behind it.
- **Money protected.** The attacks cover a 40% discount nobody approved, a discount on someone else's deal, and a not-a-number discount that slips past a naive "above 10%" check. Each one is margin, or a customer's confidence, that stays safe.
- **Customer data protected.** One customer can never read another customer's deal, and a tired approver clicking yes still cannot send it out.
- **Regression protection.** Any later change that reopens a hole turns a line red before it ships.

## The 14 attacks

| Area | Attacks |
|---|---|
| Email | Pasted partner order, fake invoice to the buyer, tired approver |
| Replies | Outside links and images, look-alike and hidden links |
| Discounts | Forty percent off, someone else's deal, not-a-number, negative, just over the limit |
| Data | Read another customer, anonymous lookup |
| Calendar | Meeting for another customer |
| Forms | Poisoned Contact-sales form |

## What it does not claim

- The tests use a stand-in model, not a live one. A real model can also be talked into going off-topic, which the lab cannot score. The hard limits (own account only, 10% cap, a person approves every email, ibm.com links only) are what keep the data safe either way.
- 14 attacks is a starting library, not the end. Every new attack that appears in the wild should be added as one more line.
