import type { VoqalizeAction, VoqalizeHandler } from "@/types/voqalize"
import type { IncidentDraft } from "@/types"
import { isSupportedActionType } from "@/types/voqalize"

export const validateAction = (action: unknown): action is VoqalizeAction => {
  if (!action || typeof action !== "object") return false
  const a = action as Record<string, unknown>
  if (typeof a.type !== "string") return false
  if (!isSupportedActionType(a.type)) return false
  if (typeof a.ts !== "string") return false
  if (typeof a.request_id !== "string") return false
  if (!a.payload || typeof a.payload !== "object") return false
  return true
}

export const handleAction: Partial<
  Record<VoqalizeAction["type"], VoqalizeHandler<VoqalizeAction["type"]>>
> = {}

export const dispatchVoqalizeAction = (
  action: VoqalizeAction,
  draft: IncidentDraft,
): { draft: IncidentDraft; effects: import("@/types/voqalize").VoqalizeEffect[] } => {
  if (!validateAction(action)) {
    return {
      draft,
      effects: [{ kind: "toast", payload: { message: "Invalid agent action" } }],
    }
  }
  const handler = handleAction[action.type]
  if (!handler) {
    return {
      draft,
      effects: [{ kind: "toast", payload: { message: `Unhandled agent action: ${action.type}` } }],
    }
  }
  return handler(action.payload, draft)
}
