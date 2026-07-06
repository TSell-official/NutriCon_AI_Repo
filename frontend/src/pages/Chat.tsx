import { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Send, Utensils, History, Copy, Trash2, Check, X, Sparkles, Box, RotateCcw, MessageSquare, Download, ChevronDown, ChevronUp } from 'lucide-react';
import { useChat } from '../hooks/useChat';
import type { ChatMessage } from '../types';
import { ChartRenderer } from '../components/ChartRenderer';

interface Props { userId: string; }



export default function Chat({ userId }: Props) {
  const { messages, isLoading, sendMessage, clearMessages, fetchHistory, loadSession, handleDeleteMessage } = useChat(userId);
  const [input, setInput] = useState('');
  const [copiedId, setCopiedId] = useState<string | null>(null);
  const [showHistory, setShowHistory] = useState(false);
  const [historyGroups, setHistoryGroups] = useState<Record<string, ChatMessage[]>>({});
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!showHistory) {
      scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: 'smooth' });
    }
  }, [messages, showHistory]);

  const handleSend = () => {
    if (!input.trim()) return;
    
    let content = input.trim();
    
    sendMessage(content);
    setInput('');
    setShowHistory(false);
  };

  const handleCopy = (id: string, content: string) => {
    navigator.clipboard.writeText(content);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  const handleLoadHistory = async () => {
    if (showHistory) {
      setShowHistory(false);
      return;
    }
    const allMsgs = await fetchHistory();
    const groups: Record<string, ChatMessage[]> = {};
    allMsgs.forEach(m => {
      const sid = m.session_id || 'unknown';
      if (!groups[sid]) groups[sid] = [];
      groups[sid].push(m);
    });
    setHistoryGroups(groups);
    setShowHistory(true);
  };

  const handleSelectSession = (sid: string) => {
    loadSession(historyGroups[sid] || [], sid);
    setShowHistory(false);
  };

  const handleNewChat = () => {
    clearMessages();
    setShowHistory(false);
  };

  const renderAssistantMessage = (content: string) => {
    const chartRegex = /```chart\s*([\s\S]*?)\s*```/g;
    const parts = [];
    let lastIndex = 0;
    let match;

    while ((match = chartRegex.exec(content)) !== null) {
      if (match.index > lastIndex) {
        parts.push({ type: 'text', content: content.substring(lastIndex, match.index) });
      }
      parts.push({ type: 'chart', content: match[1] });
      lastIndex = match.index + match[0].length;
    }
    
    if (lastIndex < content.length) {
      parts.push({ type: 'text', content: content.substring(lastIndex) });
    }

    if (parts.length === 0) parts.push({ type: 'text', content });

    const pdfRegex = /(\/api\/export\/pdf\/(plan|pantry)\/[a-zA-Z0-9_-]+)/;

    return (
      <>
        {parts.map((part, idx) => {
          if (part.type === 'chart') {
            return <ChartRenderer key={idx} jsonString={part.content} />;
          }

          const textContent = part.content;
          const pdfMatch = textContent.match(pdfRegex);
          if (pdfMatch) {
            const url = pdfMatch[0];
            const textBefore = textContent.substring(0, pdfMatch.index);
            const textAfter = textContent.substring((pdfMatch.index || 0) + url.length);
            return (
              <span key={idx}>
                {textBefore}
                <div className="my-3 block">
                  <a href={url} download target="_blank" rel="noopener noreferrer" className="inline-flex items-center gap-2 px-4 py-2 bg-orange-500 hover:bg-orange-600 text-white font-medium rounded-lg transition-colors">
                    <Download className="w-4 h-4" /> Download PDF
                  </a>
                </div>
                {textAfter}
              </span>
            );
          }

          return <span key={idx}>{textContent}</span>;
        })}
      </>
    );
  };

  return (
    <div className="flex flex-col h-full min-h-[calc(100vh-8rem)] md:min-h-[calc(100vh-4rem)] relative">
      
      {/* Header Actions */}
      <div className="absolute top-0 right-0 z-10 flex gap-2 p-4">
        <button onClick={handleLoadHistory} className="btn-secondary flex items-center gap-2 text-xs">
          <History className="w-4 h-4" /> {showHistory ? 'Close History' : 'History'}
        </button>
        {(messages.length > 0 || showHistory) && (
          <button onClick={handleNewChat} className="btn-secondary flex items-center gap-2 text-xs text-orange-500 border-orange-500/30 bg-orange-500/10 hover:bg-orange-500/20">
            <RotateCcw className="w-4 h-4" /> New Chat
          </button>
        )}
      </div>

      {/* Main Chat Area */}
      <div ref={scrollRef} className="flex-1 overflow-y-auto scrollbar-thin pb-40">
        {showHistory ? (
          <div className="max-w-4xl mx-auto space-y-4 pt-20 px-4">
            <h2 className="text-2xl font-bold mb-6 gradient-text">Previous Chats</h2>
            {Object.entries(historyGroups).length === 0 ? (
              <p className="text-white/50">No chat history found.</p>
            ) : (
              Object.entries(historyGroups)
                .sort(([, msgsA], [, msgsB]) => {
                  const dateA = new Date(msgsA[msgsA.length - 1]?.created_at).getTime();
                  const dateB = new Date(msgsB[msgsB.length - 1]?.created_at).getTime();
                  return (isNaN(dateB) ? 0 : dateB) - (isNaN(dateA) ? 0 : dateA);
                })
                .map(([sid, msgs]) => (
                <button
                  key={sid}
                  onClick={() => handleSelectSession(sid)}
                  className="w-full text-left glass-card-hover p-4 border border-white/10 rounded-xl hover:border-orange-500/50 transition-colors flex items-center gap-4 group"
                >
                  <div className="w-10 h-10 rounded-full bg-white/5 flex items-center justify-center flex-shrink-0 group-hover:bg-orange-500/20 transition-colors">
                    <MessageSquare className="w-5 h-5 text-white/50 group-hover:text-orange-500" />
                  </div>
                  <div className="overflow-hidden">
                    <h3 className="text-white font-medium truncate">
                      {msgs.find(m => m.role === 'user')?.content || 'Started with an image...'}
                    </h3>
                    <p className="text-xs text-white/40 mt-1">
                      {new Date(msgs[msgs.length - 1]?.created_at).toLocaleString()} • {msgs.length} messages
                    </p>
                  </div>
                </button>
              ))
            )}
          </div>
        ) : messages.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full pt-20">
            <motion.h1 
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              className="text-4xl md:text-6xl font-bold mb-12 text-center gradient-text"
            >
              What will you <span className="text-orange-500">cook</span> today?
            </motion.h1>
          </div>
        ) : (
          <div className="max-w-4xl mx-auto space-y-8 pt-12 px-4">
            <AnimatePresence>
              {messages.map((msg) => (
                <motion.div
                  key={msg.id}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0 }}
                  className="group relative"
                >
                  <div className="flex gap-4">
                    <div className="flex-shrink-0 mt-1">
                      {msg.role === 'assistant' ? (
                        <div className="w-8 h-8 rounded-full bg-gradient-to-br from-amber-500 to-orange-400 flex items-center justify-center shadow-lg shadow-orange-500/20">
                          <Utensils className="w-4 h-4 text-white" />
                        </div>
                      ) : (
                        <div className="w-8 h-8 rounded-full bg-white/10 flex items-center justify-center">
                          <div className="w-4 h-4 rounded-full bg-white/50" />
                        </div>
                      )}
                    </div>
                    
                    <div className="flex-1 pt-1">
                      {msg.role === 'user' ? (
                        <div className="text-white text-lg font-medium whitespace-pre-wrap">
                          {msg.content}
                        </div>
                      ) : (
                        <div className="text-white/80 text-base leading-relaxed whitespace-pre-wrap">
                          {msg.content ? (
                            renderAssistantMessage(msg.content)
                          ) : (
                            <div className="flex items-center gap-1 text-orange-500 py-1 text-sm font-medium">
                              Thinking
                              <span className="flex">
                                <span className="animate-bounce" style={{ animationDelay: '0ms' }}>.</span>
                                <span className="animate-bounce" style={{ animationDelay: '150ms' }}>.</span>
                                <span className="animate-bounce" style={{ animationDelay: '300ms' }}>.</span>
                              </span>
                            </div>
                          )}
                        </div>
                      )}
                    </div>

                    <div className="absolute right-0 top-0 opacity-0 group-hover:opacity-100 transition-opacity flex gap-2">
                      <button 
                        onClick={() => handleCopy(msg.id, msg.content)}
                        className="p-1.5 bg-white/5 rounded-md hover:bg-white/10 text-white/50 hover:text-white transition-colors"
                      >
                        {copiedId === msg.id ? <Check className="w-4 h-4 text-emerald-500" /> : <Copy className="w-4 h-4" />}
                      </button>
                      <button 
                        onClick={() => handleDeleteMessage(msg.id)}
                        className="p-1.5 bg-white/5 rounded-md hover:bg-white/10 text-white/50 hover:text-red-500 transition-colors"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </div>
                  </div>
                </motion.div>
              ))}
            </AnimatePresence>

          </div>
        )}
      </div>

      {/* Floating Input Box */}
      <div className={`absolute bottom-0 left-0 right-0 flex justify-center pb-8 pt-10 ${messages.length > 0 || showHistory ? 'bg-gradient-to-t from-[#050505] via-[#050505] to-transparent' : ''}`}>
        <div className="w-full max-w-4xl px-4 relative">


          <div className="glow-box p-2">
            <textarea
              value={input}
              onChange={e => setInput(e.target.value)}
              onKeyDown={e => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault();
                  handleSend();
                }
              }}
              placeholder="Build a meal plan for..."
              className="w-full bg-transparent text-white text-lg placeholder-white/30 resize-none outline-none p-4 min-h-[60px]"
              rows={messages.length === 0 && !showHistory ? 2 : 1}
              disabled={isLoading}
            />
            
            <div className="flex flex-wrap items-center justify-between px-2 pb-2 gap-2">
              <div className="flex flex-wrap items-center gap-2">
                
                <button 
                  onClick={() => {
                    sendMessage("Can you check my pantry and suggest a meal I can cook right now?");
                    setShowHistory(false);
                  }}
                  className="flex items-center gap-2 bg-white/5 hover:bg-white/10 border border-white/10 px-3 py-1.5 rounded-full text-sm text-white/70 transition-colors"
                >
                  <Box className="w-4 h-4" />
                  <span className="hidden sm:inline">Check Pantry</span>
                </button>
                
                <button 
                  onClick={() => {
                    sendMessage("Surprise me with a random high-protein recipe!");
                    setShowHistory(false);
                  }}
                  className="flex items-center gap-2 bg-orange-500/10 hover:bg-orange-500/20 border border-orange-500/30 px-3 py-1.5 rounded-full text-sm text-orange-500 transition-colors"
                >
                  <Sparkles className="w-4 h-4" />
                  <span className="hidden sm:inline">Surprise Me</span>
                </button>
              </div>

              <button
                onClick={handleSend}
                disabled={!input.trim() || isLoading}
                className="bg-white/10 hover:bg-white/20 disabled:opacity-30 p-2 rounded-full text-white transition-colors"
              >
                <Send className="w-5 h-5" />
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
