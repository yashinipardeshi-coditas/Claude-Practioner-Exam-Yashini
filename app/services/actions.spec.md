# Spec: services/actions.py (Action)

**Purpose:** follow-up tasks.

**Interface**
- `add_action(conn, incident_id, description, owner, due, actor, now) -> int`: description 1-300, owner 1-80, `due` optional ISO date (`YYYY-MM-DD`). Appends `action_added`.
- `toggle_action(conn, action_id, actor, now)`: open<->done; sets/clears `completed_at`; appends `action_done` or `action_reopened`.
- `list_actions(conn, incident_id) -> list[Row]`.
- `count_actions(conn, incident_id) -> {"open": n, "done": n}`.

**Rules (decided):** allowed on resolved incidents (follow-ups continue after resolution).

**Tests first:** add with and without due; bad date rejected; toggle both ways; counts; works on resolved incident; unknown id -> `NotFoundError`.
