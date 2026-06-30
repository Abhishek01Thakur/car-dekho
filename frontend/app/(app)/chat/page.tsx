"use client";

import { useEffect, useRef } from "react";

import { ChatInput } from "@/components/chat/chat-input";
import { ChatMessage } from "@/components/chat/chat-message";
import { PersonaSidebar } from "@/components/chat/persona-sidebar";
import { Button } from "@/components/ui/button";
import { useSendMessage } from "@/lib/hooks/useChat";
import { useConversationStore } from "@/lib/stores/conversationStore";

export default function ChatPage() {
  const messages = useConversationStore((s) => s.messages);
  const appendUser = useConversationStore((s) => s.appendUser);
  const reset = useConversationStore((s) => s.reset);
  const sendMessage = useSendMessage();

  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages.length, sendMessage.isPending]);

  const handleSend = (text: string) => {
    appendUser(text);
    sendMessage.mutate(text);
  };

  return (
    <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
      <div className="flex h-[calc(100vh-10rem)] flex-col lg:col-span-2">
        <div className="mb-4 flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold tracking-tight">AI Buying Advisor</h1>
            <p className="text-sm text-muted-foreground">
              Describe your needs — budget, family size, driving, city — and I&rsquo;ll
              shortlist cars for you.
            </p>
          </div>
          {messages.length > 0 && (
            <Button variant="ghost" size="sm" onClick={() => reset()}>
              New chat
            </Button>
          )}
        </div>

        <div className="flex-1 space-y-4 overflow-y-auto rounded-lg border bg-background p-4">
          {messages.length === 0 && (
            <div className="flex h-full items-center justify-center text-center text-sm text-muted-foreground">
              <p className="max-w-sm">
                Try: &ldquo;I need a family car under ₹15 lakh, mostly city driving in
                Mumbai, safety is a priority.&rdquo;
              </p>
            </div>
          )}

          {messages.map((m) => (
            <ChatMessage key={m.id} message={m} />
          ))}

          {sendMessage.isPending && (
            <div className="flex justify-start">
              <div className="rounded-lg bg-muted px-4 py-2 text-sm text-muted-foreground">
                Thinking…
              </div>
            </div>
          )}

          {sendMessage.isError && (
            <div className="flex justify-start">
              <div className="rounded-lg bg-destructive/10 px-4 py-2 text-sm text-destructive">
                {sendMessage.error.detail}
              </div>
            </div>
          )}

          <div ref={bottomRef} />
        </div>

        <div className="mt-4">
          <ChatInput onSend={handleSend} disabled={sendMessage.isPending} />
        </div>
      </div>

      <div className="lg:col-span-1">
        <PersonaSidebar />
      </div>
    </div>
  );
}
