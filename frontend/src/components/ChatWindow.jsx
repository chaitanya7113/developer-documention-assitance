
import ChatMessage from "./ChatMessage";

function ChatWindow({ messages = [], loading }) {
  return (
    <main
      className="mx-auto flex w-full max-w-3xl flex-1 flex-col gap-6 overflow-y-auto px-4 py-6"
      aria-live="polite"
    >
      {messages.map((message) => (
        <ChatMessage key={message.id} message={message} />
      ))}

      {loading && (
        <div className="flex justify-start">
          <div className="rounded-2xl bg-gray-100 px-4 py-3 text-sm text-gray-500">
            Searching documentation and generating answer...
          </div>
        </div>
      )}
    </main>
  );
}

export default ChatWindow;
