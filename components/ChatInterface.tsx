"use client";

import { useState, useRef, useEffect } from "react";
import { motion } from "framer-motion";
import { ChatMessage } from "./ChatMessage";
import { ChatInput } from "./ChatInput";
import { AgentStatus } from "./AgentStatus";
import { ScrollArea } from "./ui/scroll-area";
import { Button } from "./ui/button";
import { Settings, Moon, Sun, Trash2 } from "lucide-react";

interface Message {
  id: string;
  content: string;
  isAgent: boolean;
  timestamp: string;
}

type AgentStatusType = "thinking" | "responding" | "idle" | "processing";

export function ChatInterface() {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: "1",
      content: "Hello! I'm your AI Agent. I'm ready to help you with any questions or tasks you have. How can I assist you today?",
      isAgent: true,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    },
  ]);
  
  const [isTyping, setIsTyping] = useState(false);
  const [agentStatus, setAgentStatus] = useState<AgentStatusType>("idle");
  const [isDark, setIsDark] = useState(false);
  const scrollAreaRef = useRef<HTMLDivElement>(null);

  // API call to RAG pipeline backend
  const sendMessageToAgent = async (message: string): Promise<string> => {
    try {
      const response = await fetch('http://localhost:8000/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: message,
          conversation_id: `conv_${Date.now()}`
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      
      if (data.success) {
        return data.response;
      } else {
        throw new Error(data.error || 'Unknown error occurred');
      }
    } catch (error) {
      console.error('Error calling RAG API:', error);
      return `I apologize, but I encountered an error: ${error instanceof Error ? error.message : 'Unknown error'}. Please make sure the RAG API server is running on http://localhost:8000`;
    }
  };

  const handleSendMessage = async (content: string) => {
    const userMessage: Message = {
      id: Date.now().toString(),
      content,
      isAgent: false,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    };

    setMessages(prev => [...prev, userMessage]);
    setAgentStatus("thinking");
    setIsTyping(true);

    try {
      // Check if this is a project request
      const isProjectRequest = /build|create|make|generate/i.test(content);
      
      // Simulate agent processing
      setTimeout(() => setAgentStatus("processing"), 500);
      setTimeout(() => setAgentStatus("responding"), 1500);

      let response: string;
      
      if (isProjectRequest) {
        // Use project generation for build/create/make requests
        response = await generateProject(content);
      } else {
        // Use regular chat for questions
        response = await sendMessageToAgent(content);
      }
      
      setIsTyping(false);
      
      const agentMessage: Message = {
        id: (Date.now() + 1).toString(),
        content: response,
        isAgent: true,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      };

      setMessages(prev => [...prev, agentMessage]);
      setAgentStatus("idle");
    } catch (error) {
      setIsTyping(false);
      setAgentStatus("idle");
      console.error("Error sending message:", error);
    }
  };

  const clearChat = () => {
    setMessages([
      {
        id: "1",
        content: "Hello! I'm your AI Agent. I'm ready to help you with any questions or tasks you have. How can I assist you today?",
        isAgent: true,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      },
    ]);
  };

  // Generate project from description
  const generateProject = async (description: string) => {
    try {
      setAgentStatus("thinking");
      setIsTyping(true);

      const response = await fetch('http://localhost:8000/generate-project', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          description: description,
          save_output: true
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      
      if (data.success) {
        // Format project response
        const projectResponse = `
# Project Overview
${data.overview}

# Task Breakdown
${data.breakdown}

# Generated Components
${data.components.map((comp: any, index: number) => `
## Component ${index + 1}: ${comp.component_name}
${comp.code}
`).join('\n')}
        `.trim();

        return projectResponse;
      } else {
        throw new Error(data.error || 'Unknown error occurred');
      }
    } catch (error) {
      console.error('Error generating project:', error);
      return `I apologize, but I encountered an error generating the project: ${error instanceof Error ? error.message : 'Unknown error'}. Please make sure the RAG API server is running on http://localhost:8000`;
    } finally {
      setIsTyping(false);
      setAgentStatus("idle");
    }
  };

  const toggleTheme = () => {
    setIsDark(!isDark);
    document.documentElement.classList.toggle('dark');
  };

  useEffect(() => {
    if (scrollAreaRef.current) {
      scrollAreaRef.current.scrollTop = scrollAreaRef.current.scrollHeight;
    }
  }, [messages, isTyping]);

  return (
    <div className="h-screen flex flex-col bg-background relative overflow-hidden">
      {/* Header */}
      <motion.header
        initial={{ y: -100, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ duration: 0.6, ease: "easeOut" }}
        className="flex items-center justify-between p-6 border-b border-border/50 bg-card/50 backdrop-blur-sm relative z-10"
      >
        <div className="flex items-center gap-4">
          <motion.div
            className="h-12 w-12 bg-gradient-to-br from-primary to-accent rounded-2xl flex items-center justify-center pulse-glow"
            whileHover={{ rotateY: 180, scale: 1.1 }}
            transition={{ duration: 0.6 }}
            style={{ transformStyle: "preserve-3d" }}
          >
            <motion.div
              className="text-primary-foreground font-bold text-lg"
              initial={{ rotateY: 0 }}
              whileHover={{ rotateY: 180 }}
              transition={{ duration: 0.6 }}
            >
              AI
            </motion.div>
          </motion.div>
          <div>
            <h1 className="text-xl font-semibold">AI Agent</h1>
            <p className="text-sm text-muted-foreground">Your intelligent assistant</p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <motion.div whileHover={{ scale: 1.05 }} whileTap={{ scale: 0.95 }}>
            <Button
              variant="ghost"
              size="icon"
              onClick={clearChat}
              className="h-10 w-10 rounded-full hover:bg-destructive/10 hover:text-destructive"
            >
              <Trash2 className="h-4 w-4" />
            </Button>
          </motion.div>
          
          <motion.div whileHover={{ scale: 1.05 }} whileTap={{ scale: 0.95 }}>
            <Button
              variant="ghost"
              size="icon"
              onClick={toggleTheme}
              className="h-10 w-10 rounded-full"
            >
              {isDark ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </Button>
          </motion.div>
          
          <motion.div whileHover={{ scale: 1.05 }} whileTap={{ scale: 0.95 }}>
            <Button
              variant="ghost"
              size="icon"
              className="h-10 w-10 rounded-full"
            >
              <Settings className="h-4 w-4" />
            </Button>
          </motion.div>
        </div>
      </motion.header>

      {/* Agent Status */}
      <AgentStatus status={agentStatus} responseTime={250} />

      {/* Chat Messages */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 0.8, delay: 0.2 }}
        className="flex-1 relative"
      >
        <ScrollArea ref={scrollAreaRef} className="h-full px-6 py-6">
          <div className="max-w-4xl mx-auto space-y-4">
            {messages.map((message) => (
              <ChatMessage
                key={message.id}
                message={message.content}
                isAgent={message.isAgent}
                timestamp={message.timestamp}
              />
            ))}
            
            {isTyping && (
              <ChatMessage
                message=""
                isAgent={true}
                timestamp="now"
                isTyping={true}
              />
            )}
          </div>
        </ScrollArea>
      </motion.div>

      {/* Chat Input */}
      <div className="p-6 bg-background/80 backdrop-blur-sm border-t border-border/50">
        <div className="max-w-4xl mx-auto">
          <ChatInput onSendMessage={handleSendMessage} isLoading={isTyping} />
        </div>
      </div>
    </div>
  );
}