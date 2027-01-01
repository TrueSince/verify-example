# RET-42 · Returns support

## 3.1 Debug logs

For troubleshooting returns, support logs in the EU may keep order IDs and returns case IDs for up to 14 days. Never log an email address. No AI processing is permitted.

## 3.2 Follow-up

Support may keep the customer email in the returns CRM for up to 60 days to contact the customer. No AI processing is permitted.

## 3.3 Operational follow-up

The service owner must confirm the logs expire on schedule. The observed configuration alone cannot prove deletion.

## Decision table

<!-- truesince:begin -->
| approval | section | data | purpose | recipient | max_retention_days | ai_use |
| --- | --- | --- | --- | --- | --- | --- |
| LOG | 3.1 | @Support / references | Troubleshoot returns | Support logs / EU | 14 | none |
| CRM | 3.2 | Customer.Email | Contact customer | Returns CRM | 60 | none |
<!-- truesince:end -->
