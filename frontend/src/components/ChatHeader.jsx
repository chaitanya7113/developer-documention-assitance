import { useState } from "react";

function ChatHeader({ live }) {

   
    
  return (
    <header className="sticky top-0 w-full flex items-center justify-between  px-6 py-2 bg-gray-800">
      {/* Brand */}
      <div className="flex items-center gap-3">
        

        <div>
          <h2 className="text-lg font-semibold text-gray-900">
            DevDocs AI
          </h2>
          <p className="text-xs text-gray-500">
            RAG-powered documentation assistant
          </p>
        </div>
      </div>

      {/* Assistant Status */}
      <div className="flex items-center gap-2 rounded-full bg-gray-700 px-3 py-2">
        <span className="h-2 w-2 rounded-full"  style={{ backgroundColor: live ? '#10b981' : '#ef4444' }}></span>
        <span className="text-sm font-medium text-white">
          AI Assistant
        </span>
      </div>
    </header>
  );
}

export default ChatHeader;
