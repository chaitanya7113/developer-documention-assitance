import { useState } from "react";

function ChatHeader({ live }) {

   
    
  return (
    <header className="sticky top-0 w-full flex items-center justify-between px-3 py-1.5 sm:px-6 sm:py-2 bg-gray-800">
      {/* Brand */}
      <div className="flex items-center gap-2">
        

        <div>
          <h2 className="text-base sm:text-lg font-semibold text-gray-100">
            DevDocs AI
          </h2>
          <p className="text-[10px] sm:text-xs text-gray-500">
            RAG-powered documentation assistant
          </p>
        </div>
      </div>

      {/* Assistant Status */}
      <div className="flex items-center gap-2 rounded-full bg-gray-700 px-2 py-1.5 sm:gap-2 sm:px-3 sm:py-2">
        <span className="h-2 w-2 rounded-full"  style={{ backgroundColor: live ? '#10b981' : '#ef4444' }}></span>
        <span className="text-xs sm:text-sm font-medium text-white">
          AI Assistant
        </span>
      </div>
    </header>
  );
}

export default ChatHeader;
