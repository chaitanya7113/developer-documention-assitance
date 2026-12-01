import { Prism as SyntaxHighlighter } from "react-syntax-highlighter";
import { oneDark } from "react-syntax-highlighter/dist/esm/styles/prism";
import ReactMarkdown from "react-markdown";

function ChatMessage({ message }) {
  return (
    <div
      className={`flex ${
        message.role === "user" ? "justify-end" : "justify-start"
      }`}
    >
      <div
        className={`max-w-[85%] rounded-2xl px-4 py-3 ${
          message.role === "user"
            ? "bg-blue-600 text-white"
            : "bg-gray-800 text-gray-100"
        }`}
      >
        {message.role === "user" ? (
          <p className="whitespace-pre-wrap text-sm leading-6">
            {message.content}
          </p>
        ) : (
          
<div className="max-w-none text-sm leading-7">
  <ReactMarkdown
    components={{
      h1: ({ children }) => (
        <h1 className="mb-4 mt-5 text-2xl font-bold text-white">
          {children}
        </h1>
      ),
      h2: ({ children }) => (
        <h2 className="mb-3 mt-5 text-xl font-semibold text-white">
          {children}
        </h2>
      ),
      h3: ({ children }) => (
        <h3 className="mb-2 mt-4 text-lg font-semibold text-white">
          {children}
        </h3>
      ),
      p: ({ children }) => (
        <p className="mb-3 text-gray-200 last:mb-0">
          {children}
        </p>
      ),
      ul: ({ children }) => (
        <ul className="mb-3 ml-5 list-disc space-y-1">
          {children}
        </ul>
      ),
      ol: ({ children }) => (
        <ol className="mb-3 ml-5 list-decimal space-y-1">
          {children}
        </ol>
      ),
      li: ({ children }) => (
        <li className="pl-1 text-gray-200">{children}</li>
      ),
      strong: ({ children }) => (
        <strong className="font-semibold text-white">
          {children}
        </strong>
      ),
      
code: ({ className, children, ...props }) => {
  const match = /language-(\w+)/.exec(className || "");
  const language = match ? match[1] : null;

  // Fenced code block
  if (language) {
    return (
      <SyntaxHighlighter
        language={language}
        style={oneDark}
        PreTag="div"
        customStyle={{
          margin: "12px 0",
          padding: "16px",
          borderRadius: "12px",
          fontSize: "13px",
          overflowX: "auto",
        }}
      >
        {String(children).replace(/\n$/, "")}
      </SyntaxHighlighter>
    );
  }

  // Inline code
  return (
    <code
      className="rounded bg-gray-950 px-1.5 py-0.5 text-sm text-blue-300"
      {...props}
    >
      {children}
    </code>
  );
},

    }}
  >
    {message.content}
  </ReactMarkdown>
</div>

        )}
      </div>
    </div>
  );
}

export default ChatMessage;
