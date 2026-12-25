# iPhone Notification Bookkeeping

## Set up the capture chain

- Check memory and the workspace for an existing ledger, sync script, dashboard and report schedule before building anything new. Extend the system that is already running instead of starting a second one.

- State the coverage boundary plainly at the start. This method captures payment notifications and bank messages that reach the phone, and a payment made from a balance without an amount in its notification can be missed until statement reconciliation.

- Use a dedicated mailbox that receives only forwarded bookkeeping mail. Keep it separate from the user's everyday mailbox so the ledger never depends on reading personal mail.

- Verify the connected mailbox is the dedicated one before reading it. Compare the account the connector returns with the address the user gave, and stop if they differ.

- Leave account creation, passwords and verification codes to the user. Ask only for the mailbox address once the account exists.

- Check the iOS version on the user's phone and confirm in Shortcuts whether a notification trigger is available for payment apps. Fall back to bank message forwarding for any channel the phone cannot trigger on.

## Configure the Shortcuts automations

- Build one automation per channel and test it with a real small transaction before adding the next channel. A channel counts as working only after a forwarded mail arrives and parses into the ledger.

- Give every forwarded mail a subject the parser can route on, such as `[记账] sms`, `[记账] alipay` and `[记账] wechat`. Delete the default body text and insert the trigger variable itself, using the message content for bank messages and the whole notification for payment apps, and never use the shortcut input variable, which is empty when a trigger starts the automation.

- Turn off the compose sheet and any save as draft option on the send mail action. Turn on running without confirmation and allow the automation to run while the phone is locked.

- Filter bank messages by the exact sender shown in the Messages app plus a body condition such as containing `元`. Create a separate automation for each bank sender instead of trying to cover every bank in one filter.

- Filter Alipay notifications on the body containing `元` only. Do not add a title condition, because payment notification titles rarely contain the amount unit.

- Filter WeChat notifications on the title containing `微信支付` plus the body containing `元`. The title condition is what keeps ordinary chat messages out of the ledger mailbox.

- Treat multiple filter conditions as conditions that must all match at once. A title condition copied from the body condition, such as a title containing `元`, silently blocks every notification on that channel.

- Check the phone settings that feed the trigger. The payment app needs notifications allowed with lock screen and notification centre display, and WeChat needs message details shown in notifications so the amount is present.

- Check amount formats before blaming a channel. A receipt written with a currency symbol and no `元` can be blocked by the body filter, so loosen the Alipay filter and reject non-transactions during parsing when receipts keep going missing, while keeping the WeChat title filter tight.

## Parse, reject and deduplicate

- Extract the amount, direction, merchant, card tail and original transaction time from the forwarded text. Take the transaction time from the original message rather than the mail arrival time, because forwarding can arrive well after the payment.

- Avoid picking up balance, limit or points figures as the transaction amount. Anchor the amount to the payment wording in the message.

- Reject verification codes, failed or pending payments, bill reminders, limit notices, marketing and messages with no amount. Keep rejected items in a separate audit record with the reason, outside the ledger totals. Treat investment subscriptions under the investment rule below instead of rejecting them for being pending or failed.

- Merge the same transaction reported by two channels, such as a payment app notification and the bank message for a card payment. Match on amount and direction with original transaction times within about ten minutes of each other, and keep the record with the merchant name.

- Make syncing idempotent by remembering which mailbox messages have already been processed. Running sync twice in a row must add nothing the second time.

- Record transfers between the user's own accounts, including wallet withdrawals to their own bank card, as transfers. Keep them out of both income and spending totals.

- Record fund and other investment purchases, including recurring investment plan subscriptions, as investment transfers rather than spending, and record redemptions and refunds of failed subscriptions as investment transfers in rather than income. Collapse the reminder, app notification and bank message for one subscription into a single entry, track it as pending with its expected confirmation date, and when confirmation fails keep the transfer out and add the refund as a transfer in so the pair nets to zero.

- Mark any transaction entered by hand from a screenshot or statement as a manual entry. A delayed forward of the same transaction must then merge into it instead of counting twice.

## Troubleshoot a missing forward

- Check the dedicated mailbox yourself before asking the user anything. Report plainly whether the forward arrived, and give one next action at a time instead of repeating the same questions.

- Ask for a screenshot of the automation when the configuration is in doubt, and point at each wrong field in turn with the exact value it should hold. Check the filter conditions, the body variable, the compose sheet switch, the confirmation switch and the locked running switch.

- Work through the likely causes in order. The usual ones are a filter condition that can never match, the compose sheet left on, locked running left off, notifications not displayed, and mail stuck in the outbox or drafts of the phone mail app.

- Allow for delayed delivery before declaring a channel broken. A forward can arrive long after the transaction, so recheck the mailbox later and rely on deduplication when it lands.

- Park the troubleshooting if the user redirects to other work, and pick it up when they return to it.

## Report and reconcile

- Sync the mailbox, parse and deduplicate before every report. Never report from stale ledger data when new forwards may be waiting.

- State the period each report covers and whether it shows the previous day, week or month. Keep the user's chosen report times and timezone as they set them.

- Show income, spending, their net and transaction count, plus category totals and recent transactions. Show investment transfers as their own net figure and name subscriptions still awaiting confirmation. Include the data quality counts for merged duplicates, rejected non-transactions and transactions whose category still needs the user's confirmation.

- Name any channel that has not yet been verified by a real transaction, and do not present the ledger as complete while a channel is untested.

- Reconcile against bank and payment app statements at month end. Add missed transactions as manual entries and note which channel missed them so the filters can be tightened or loosened.

## Available connectors

- [Gmail](/opt/hatch/connectors/gmail/CONNECTOR.md) for reading the dedicated bookkeeping mailbox when the user chose Gmail for it.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Prefer card payments over balance payments when the user wants fuller capture, because a card payment usually produces both a payment app notification and a bank message.

- Use statement exports as the backstop for any channel that cannot forward notifications.
