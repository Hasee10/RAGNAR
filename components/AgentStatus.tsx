"use client";

import { motion } from "motion/react";
import { Activity, Zap, Brain, Cpu } from "lucide-react";
import { Card } from "./ui/card";

interface AgentStatusProps {
  status: "thinking" | "responding" | "idle" | "processing";
  model?: string;
  responseTime?: number;
}

export function AgentStatus({ status, model = "GPT-4", responseTime }: AgentStatusProps) {
  const statusConfig = {
    thinking: {
      icon: Brain,
      label: "Thinking...",
      color: "text-yellow-500",
      bgColor: "bg-yellow-500/10",
      animation: "pulse",
    },
    responding: {
      icon: Zap,
      label: "Responding",
      color: "text-primary",
      bgColor: "bg-primary/10",
      animation: "bounce",
    },
    idle: {
      icon: Activity,
      label: "Ready",
      color: "text-green-500",
      bgColor: "bg-green-500/10",
      animation: "none",
    },
    processing: {
      icon: Cpu,
      label: "Processing",
      color: "text-blue-500",
      bgColor: "bg-blue-500/10",
      animation: "spin",
    },
  };

  const config = statusConfig[status];
  const Icon = config.icon;

  return (
    <motion.div
      initial={{ opacity: 0, x: -20 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.5 }}
      className="fixed top-6 left-6 z-10"
    >
      <Card className="p-4 bg-card/80 backdrop-blur-sm border border-border/50 shadow-lg">
        <div className="flex items-center gap-3">
          <motion.div
            className={`p-2 rounded-full ${config.bgColor}`}
            animate={
              config.animation === "pulse"
                ? { scale: [1, 1.1, 1] }
                : config.animation === "bounce"
                ? { y: [0, -4, 0] }
                : config.animation === "spin"
                ? { rotate: 360 }
                : {}
            }
            transition={{
              duration: config.animation === "spin" ? 1 : 2,
              repeat: config.animation !== "none" ? Infinity : 0,
              ease: "easeInOut",
            }}
          >
            <Icon className={`h-4 w-4 ${config.color}`} />
          </motion.div>
          
          <div className="flex flex-col">
            <span className="text-sm font-medium">{config.label}</span>
            <div className="flex items-center gap-2 text-xs text-muted-foreground">
              <span>{model}</span>
              {responseTime && (
                <>
                  <span>•</span>
                  <span>{responseTime}ms</span>
                </>
              )}
            </div>
          </div>
        </div>

        {/* Status indicator line */}
        <motion.div
          className="mt-3 h-1 bg-muted rounded-full overflow-hidden"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.2 }}
        >
          <motion.div
            className={`h-full bg-gradient-to-r from-primary to-accent`}
            initial={{ width: "0%" }}
            animate={{
              width: status === "idle" ? "100%" : ["0%", "100%", "0%"],
            }}
            transition={{
              duration: status === "idle" ? 0.5 : 2,
              repeat: status === "idle" ? 0 : Infinity,
              ease: "easeInOut",
            }}
          />
        </motion.div>
      </Card>
    </motion.div>
  );
}