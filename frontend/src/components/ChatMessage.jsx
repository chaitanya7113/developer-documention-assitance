import { Prism as SyntaxHighlighter } from "react-syntax-highlighter";
import { oneDark } from "react-syntax-highlighter/dist/esm/styles/prism";
import ReactMarkdown from "react-markdown";
import { useState } from "react";

function CodeBlock({ language, children }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(String(children));
      setCopied(true);
      setTimeout(() => setCopied(false), 2000); // 2 second later copied state reset

    } catch (error) {
      console.error("Failed to copy text: ", error);
    }
  };



  return (
    <div className="my-3 overflow-hidden rounded-xl">
      {/* Header */}
      <div className="flex items-center justify-between bg-gray-950 px-4 py-2">
        <span className="text-xs text-gray-400">
          {language || "code"}
        </span>

        <button
          type="button"
          onClick={handleCopy}
          className="text-xs text-gray-300 hover:text-white"
        >
          {copied ? "Copied!" : "Copy"}
        </button>
      </div>

      {/* Code */}
      <SyntaxHighlighter
        language={language}
        style={oneDark}
        PreTag="div"
        customStyle={{
          margin: 0,
          padding: "16px",
          fontSize: "13px",
          overflowX: "auto",
        }}
      >
        {String(children).replace(/\n$/, "")}
      </SyntaxHighlighter>
    </div>
  );
}

function ChatMessage({ message }) {
  return (
    <div
      className={`flex ${message.role === "user" ? "justify-end" : "justify-start"
        }`}
    >
      <div
        className={`max-w-[85%] rounded-2xl px-4 py-3 ${message.role === "user"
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
                      <CodeBlock language={language}>
                        {String(children).replace(/\n$/, "")}
                      </CodeBlock>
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

            {message.citations?.length > 0 && (
              <div className="mt-5 border-t border-gray-700 pt-3">
                <h4 className="mb-2 text-xs font-semibold uppercase tracking-wide text-gray-400">
                  Sources
                </h4>

                <div className="space-y-2">
                  {message.citations.map((citation, index) => (
                    <a
                      key={`${citation.url}-${index}`}
                      href={citation.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="block rounded-lg bg-gray-900 px-3 py-2 hover:bg-gray-700"
                    >
                      <p className="text-sm font-medium text-blue-400">
                        {citation.title}
                      </p>
                      <p className="text-xs text-gray-400">
                        {citation.section}
                      </p>
                    </a>
                  ))}
                </div>
              </div>
            )}
          </div>

        )}
      </div>
    </div>
  );
}

export default ChatMessage;
