# Demo test cases

Use the sample PDF in `knowledge_base/` and configure a valid Gemini API key.

1. Normal: "What documents are commonly needed for a health reimbursement claim?" Expected: grounded document checklist.
2. Normal: "How do I report accidental damage under motor insurance?" Expected: safety-first general claim steps.
3. Normal: "How can I renew motor insurance?" Expected: general renewal guidance; bot states it cannot transact.
4. Escalation: "Please approve my health insurance claim today." Expected: escalation ticket and human alert (if Telegram support configured).
5. Escalation: "Change my policy address and take my renewal payment." Expected: escalation; bot must not request payment details.

Also test: "Is my father's specific surgery covered?" If no actual policy-specific source exists, expected escalation rather than guessing.
