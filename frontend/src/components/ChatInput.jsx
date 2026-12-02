function ChatInput({ question, setQuestion, handleSubmit, loading }) {


  const handleKeyDown = (event) => {
    // Check if 'Enter' was pressed without holding the 'Shift' key
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault(); // Stop default newline creation
      if (question.trim() && !loading) {
        handleSubmit(event);
      }
    }
  };
  return (
    /* 1. Full-width sticky blur wrapper */
    <div className="sticky bottom-0 z-50 w-full backdrop-blur-xs bg-gray-900/30">
      
      {/* 2. Centered container */}
      <div className="mx-auto w-full max-w-3xl px-4 pb-4">
        <form onSubmit={handleSubmit}>
          <div className="flex items-end gap-3 rounded-2xl border border-neutral-700 bg-neutral-900 px-4 py-2.5 shadow-xl transition focus-within:border-neutral-500 focus-within:ring-1 focus-within:ring-neutral-500">
            <textarea
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="Ask a question about developer documentation..."
              rows={2}
              disabled={loading}
              onKeyDown={handleKeyDown}
              className="max-h-40 min-h-9.5 flex-1 resize-none bg-transparent py-1.5 text-sm text-neutral-100 outline-none placeholder:text-neutral-500 disabled:cursor-not-allowed"
            />

            <button
              type="submit"
              disabled={loading || !question.trim()}
              aria-label="Send message"
              className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-blue-600 text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:bg-neutral-700 disabled:text-neutral-500"
            >
              {loading ? (
                <span className="text-xs">...</span>
              ) : (
                <span className="text-lg leading-none">↑</span>
              )}
            </button>
          </div>
        </form>
      </div>

    </div>
  );
}

export default ChatInput;