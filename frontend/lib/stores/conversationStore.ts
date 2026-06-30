import { create } from "zustand";
import { persist, createJSONStorage } from "zustand/middleware";

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  intent?: string;
}

interface ConversationState {
  /** Returned by the backend on the first /chat turn; reused for memory thereafter. */
  sessionId: string | null;
  messages: ChatMessage[];
  /** Accumulated persona_updates across the whole conversation. */
  persona: Record<string, unknown>;

  appendUser: (content: string) => void;
  appendAssistant: (content: string, intent?: string) => void;
  setSessionId: (id: string) => void;
  mergePersona: (updates: Record<string, unknown>) => void;
  reset: () => void;
}

function newId() {
  if (typeof crypto !== "undefined" && "randomUUID" in crypto) {
    return crypto.randomUUID();
  }
  return `${Date.now()}-${Math.round(Math.random() * 1e6)}`;
}

export const useConversationStore = create<ConversationState>()(
  persist(
    (set) => ({
      sessionId: null,
      messages: [],
      persona: {},

      appendUser: (content) =>
        set((s) => ({
          messages: [...s.messages, { id: newId(), role: "user", content }],
        })),

      appendAssistant: (content, intent) =>
        set((s) => ({
          messages: [
            ...s.messages,
            { id: newId(), role: "assistant", content, intent },
          ],
        })),

      setSessionId: (id) => set({ sessionId: id }),

      mergePersona: (updates) =>
        set((s) => ({ persona: { ...s.persona, ...updates } })),

      reset: () => set({ sessionId: null, messages: [], persona: {} }),
    }),
    {
      name: "carcompass-conversation",
      storage: createJSONStorage(() => localStorage),
    },
  ),
);
