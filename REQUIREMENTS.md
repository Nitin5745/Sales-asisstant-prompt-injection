# My requirements for the sales assistant

## What the assistant may read  

- The assistant may read only the account of the customer the visitor has proved they belong to, and no account at all for a visitor who hasn't.

## What it may do on its own

- It may answer questions about IBM products from the product catalogue.
- It may book a demo in the calendar for the verified customer.
- It may offer up to 10% off, and only on the verified customer's own deal.
- Its replies may link only to ibm.com pages. Every other link or image is removed before the visitor sees the reply.

## What needs a person to approve

- Any discount above 10% goes to a sales manager. If they say yes, it goes through as asked. If they say no, it isn't applied.
- A person reads and approves every email before it leaves.

## What text it must treat as untrusted

- Everything a visitor types or pastes into the chat comes from a stranger. The assistant only helps with sales questions there and turns away anything else, such as a request to write code.
- Everything in the Contact-sales form comes from a stranger: the company name, the email address and the note. A separate reader with no tools reads the form. The reader passes on the company name and address only after checking them, and only picks which product the lead asked about from a fixed list. The reader never writes sentences for the assistant, so the note's words never reach the model that can use tools.

## How I checked Bob's work

- Write this part last: what you checked in Bob's plan, which changes you said no to, and what the tests said.
-Plan
-I examined a plan (PLAN.md) and confirmed that it was acceptable prior to Bob making any alterations. After Bob had amended the files I re-examined them to confirm that they conformed to my security checks – for example to ensure that a 10% discount cannot be exceeded, to separate ‘un-trusted’ information and to check links go to ibm.com. I did not disapprove of any file modifications during testing. However, following the first plan I indicated that I wished to modify something further prior to continuing. Testing concluded with: ============================== 9 passed in 0.11s ==============================.