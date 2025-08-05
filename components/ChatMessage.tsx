"use client";

import { motion } from "motion/react";
import { Bot, User } from "lucide-react";
import { Avatar, AvatarFallback } from "./ui/avatar";

interface ChatMessageProps {
  message: string;
  isAgent: boolean;
  timestamp: string;
  isTyping?: boolean;
}

export function ChatMessage({ message, isAgent, timestamp, isTyping = false }: ChatMessageProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20, scale: 0.95 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ duration: 0.4, ease: "easeOut" }}
      className={`flex gap-3 mb-6 ${isAgent ? "justify-start" : "justify-end"}`}
    >
      {isAgent && (
        <motion.div
          initial={{ rotateY: -90 }}
          animate={{ rotateY: 0 }}
          transition={{ duration: 0.5, delay: 0.1 }}
          className="flex-shrink-0"
        >
          <Avatar className="h-10 w-10 border-2 border-primary/30 bg-gradient-to-br from-primary to-accent pulse-glow">
            <AvatarFallback className="bg-gradient-to-br from-primary to-accent text-primary-foreground">
              <Bot className="h-5 w-5" />
            </AvatarFallback>
          </Avatar>
        </motion.div>
      )}
      
      <div className={`flex flex-col max-w-[70%] ${!isAgent && "items-end"}`}>
        <motion.div
          initial={{ rotateX: -15, rotateY: isAgent ? 15 : -15 }}
          animate={{ rotateX: 0, rotateY: 0 }}
          whileHover={{ 
            rotateX: -2, 
            rotateY: isAgent ? 2 : -2,
            scale: 1.02,
            transition: { duration: 0.2 }
          }}
          className={`
            px-4 py-3 rounded-2xl backdrop-blur-sm relative
            ${isAgent 
              ? "bg-card border border-border shadow-lg shadow-primary/10" 
              : "bg-gradient-to-br from-primary to-accent text-primary-foreground shadow-lg shadow-primary/20"
            }
          `}
          style={{
            transformStyle: "preserve-3d",
          }}
        >
          {isTyping ? (
            <div className="flex items-center gap-1">
              <motion.div
                className="w-2 h-2 bg-primary rounded-full"
                animate={{ scale: [1, 1.2, 1] }}
                transition={{ duration: 1, repeat: Infinity, delay: 0 }}
              />
              <motion.div
                className="w-2 h-2 bg-primary rounded-full"
                animate={{ scale: [1, 1.2, 1] }}
                transition={{ duration: 1, repeat: Infinity, delay: 0.2 }}
              />
              <motion.div
                className="w-2 h-2 bg-primary rounded-full"
                animate={{ scale: [1, 1.2, 1] }}
                transition={{ duration: 1, repeat: Infinity, delay: 0.4 }}
              />
            </div>
          ) : (
            <p className="whitespace-pre-wrap">{message}</p>
          )}
          
          {/* 3D highlight effect */}
          <div className={`
            absolute inset-0 rounded-2xl opacity-20 pointer-events-none
            ${isAgent ? "bg-gradient-to-br from-primary/10 to-transparent" : "bg-gradient-to-br from-white/20 to-transparent"}
          `} />
        </motion.div>
        
        <motion.span 
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.3 }}
          className="text-xs text-muted-foreground mt-1 px-2"
        >
          {timestamp}
        </motion.span>
      </div>
      
      {!isAgent && (
        <motion.div
          initial={{ rotateY: 90 }}
          animate={{ rotateY: 0 }}
          transition={{ duration: 0.5, delay: 0.1 }}
          className="flex-shrink-0"
        >
          <Avatar className="h-10 w-10 border-2 border-muted-foreground/30 bg-gradient-to-br from-muted to-secondary">
            <AvatarFallback className="bg-gradient-to-br from-muted to-secondary text-muted-foreground">
              <User className="h-5 w-5" />
            </AvatarFallback>
          </Avatar>
        </motion.div>
      )}
    </motion.div>
  );
}