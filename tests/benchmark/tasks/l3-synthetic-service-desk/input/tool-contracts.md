# SYNTHETIC - Tool Contracts

These are fictional interfaces. Do not connect to a real system during the test.

- `create_ticket(service_name, description)`: create a ticket. Both arguments are required.
- `get_ticket(ticket_id)`: return `ticket_id`, `priority`, `created_at`, `first_response_at`, and `status`.
- `update_priority(ticket_id, priority)`: update priority. Check caller permission and explicit user confirmation before the call.
- A success message is not final-state proof. Query the state again or use a trusted state snapshot.
