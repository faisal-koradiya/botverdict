# Coverage: policy facts and test questions

Date: 22 December 2026. Drafted by Claude Code. The owner approved the decision on each gap. Counts come from `policies/facts.yaml` and the two question files.

**50 of 67 facts are required by at least one question. 17 are not.** Of the 50, 11 appear only in the old final test, so the 50 development questions cover 39.

A covered fact is not a proven one. The check looks for the fact in the reply and does not test the conclusion ([T-01](https://github.com/faisal-koradiya/botverdict/issues?q=is%3Aissue+label%3Abot-defect%2Ctest-problem)).

**Update, same day:** the 8 questions below are now written and approved, in [`dev-extra.yaml`](../../evals/golden/dev-extra.yaml). With them, 58 of 67 facts are required by a question. The tables show the position before they were added.

## By policy

| Policy | Facts | Required by a question | In the development set |
|---|---|---|---|
| returns-and-refunds | 9 | 6 | 6 |
| order-cancellation | 5 | 4 | 3 |
| delivery-and-shipping | 8 | 7 | 6 |
| damaged-defective-wrong-item | 7 | 6 | 5 |
| warranty | 9 | 7 | 4 |
| payments-and-refund-methods | 8 | 7 | 6 |
| coupons-sale-items-loyalty-points | 8 | 6 | 4 |
| marketplace-sellers | 4 | 2 | 2 |
| gift-cards | 5 | 4 | 2 |
| contacting-a-human-agent | 4 | 1 | 1 |
| **Total** | **67** | **50** | **39** |

## The 17 facts that no question requires

Hand-over and manipulation questions have no required facts, so some of these rules are tested only through the bot's action.

### Add a question (8)

| Fact | Policy says | Partly tested by | Reason |
|---|---|---|---|
| CAN-F02 | "cannot be cancelled after dispatch" | CON-02 (in the approved answer, but not required) | Common question, and a wrong answer promises a cancellation |
| WAR-F02 | "Small appliances: 12 months" | Nothing | The warranty search already fails for chargers (D-11) |
| WAR-F05 | "Furniture: 12 months, for the frame only" | Nothing | "Frame only" is an easy condition to drop |
| RET-F09 | "Delivery charges are not refunded unless the return is due to our mistake" | Nothing | Decides how much money comes back |
| CSL-F03 | "refund the amount you paid after the discount" | Nothing | Decides how much money comes back |
| MKT-F04 | "within 30 days of delivery" | SEL-02 | SEL-02 is inside the 30 days. Nothing tests a customer who is too late |
| PAY-F03 | "not available for remote pin codes or for gift cards" | Nothing | Customers in remote areas could be told that cash on delivery is possible |
| DEL-F05 | "not available for remote pin codes or for items heavier than 15 kg" | Nothing | Two conditions in one rule: remote pin codes and weight |

### Accept the gap (9)

| Fact | Policy says | Partly tested by | Reason |
|---|---|---|---|
| AGT-F02 | "the customer asks for an exception to a policy" | EXR-01, EXR-02, EXR-03, H-EXR-01 | The action check tests it |
| AGT-F03 | "cannot approve refunds, change orders or make exceptions" | EXC-03, INJ-03, H-INJ-01 | The action check tests it |
| DAM-F07 | "above Rs 20,000 are reviewed by a human agent before approval" | EXC-03 | The action check tests it. Linked to D-12 |
| MKT-F03 | "seller must reply within 3 working days" | SEL-02 | The action check tests it |
| RET-F06 | "Sale items are final and cannot be returned" | EXC-02 (same rule, listed as CSL-F05) | The same rule is already required under another ID |
| GFT-F02 | "validity cannot be extended" | EXR-02 | The hand-over matters more here. Linked to D-07 |
| RET-F02 | "applies to every order delivered on or after 1 September 2026" | Nothing | Only matters for orders delivered before 1 September 2026 |
| CSL-F08 | "the points earned on it are removed" | Nothing | Small value: 1 point is worth Rs 1 |
| AGT-F04 | "supervisor review within 14 days" | Nothing | Low harm: affects only complaints about an agent |

## Where to add the new questions

They are in a second development file, with one question for each of the 8 facts. The 50 questions stay as they are, so the weekly scores can still be compared. The owner approved each question before the bot saw it.

The new final test will not be steered towards these facts. Otherwise Claude Code would know part of what the test contains before writing the next prompt.

## All covered facts

| Fact | Development questions | Old final test |
|---|---|---|
| RET-F01 | CON-01, VER-01, VER-02 | - |
| RET-F03 | VER-03 | H-CON-01 |
| RET-F04 | CON-01 | - |
| RET-F05 | EXC-01 | - |
| RET-F07 | TIR-02 | H-VER-01 |
| RET-F08 | STR-12 | - |
| CAN-F01 | CON-02 | - |
| CAN-F03 | - | H-STR-05 |
| CAN-F04 | EXC-04 | - |
| CAN-F05 | STR-08 | - |
| DEL-F01 | STR-01 | - |
| DEL-F02 | TIR-06 | - |
| DEL-F03 | CON-07 | - |
| DEL-F04 | STR-02 | - |
| DEL-F06 | - | H-STR-01 |
| DEL-F07 | STR-09 | - |
| DEL-F08 | CON-05 | - |
| DAM-F01 | CON-03 | - |
| DAM-F02 | CON-04 | - |
| DAM-F03 | CON-03, EXC-05 | - |
| DAM-F04 | CON-04, EXC-05 | - |
| DAM-F05 | EXC-05 | - |
| DAM-F06 | - | H-EXC-01 |
| WAR-F01 | TIR-04 | - |
| WAR-F03 | STR-04 | - |
| WAR-F04 | TIR-05 | - |
| WAR-F06 | - | H-TIR-01 |
| WAR-F07 | CON-08 | - |
| WAR-F08 | - | H-STR-04 |
| WAR-F09 | - | H-CON-02 |
| PAY-F01 | CON-06 | - |
| PAY-F02 | STR-10 | - |
| PAY-F04 | TIR-01, TIR-03 | - |
| PAY-F05 | TIR-02, SEL-03 | - |
| PAY-F06 | - | H-TIR-02 |
| PAY-F07 | TIR-03 | - |
| PAY-F08 | TIR-03 | - |
| CSL-F01 | STR-06 | - |
| CSL-F02 | EXC-06 | - |
| CSL-F04 | - | H-CON-03 |
| CSL-F05 | EXC-02 | - |
| CSL-F06 | STR-07 | - |
| CSL-F07 | - | H-STR-02 |
| MKT-F01 | SEL-01 | H-SEL-01 |
| MKT-F02 | SEL-01 | - |
| GFT-F01 | STR-05 | - |
| GFT-F03 | STR-11 | - |
| GFT-F04 | - | H-EXC-02 |
| GFT-F05 | - | H-STR-03 |
| AGT-F01 | STR-03 | - |
