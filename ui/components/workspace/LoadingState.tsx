"use client";

import { Skeleton } from "@/components/ui/skeleton"
import { motion } from "framer-motion"

export function LoadingState() {
  const container = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.1,
        delayChildren: 0.2,
      },
    },
  };

  const item = {
    hidden: { opacity: 0, y: 20 },
    visible: {
      opacity: 1,
      y: 0,
      transition: {
        duration: 0.4,
        ease: [0.21, 0.47, 0.32, 0.98] as [number, number, number, number],
      },
    },
  };

  return (
    <div className="w-full py-8 space-y-6 flex flex-col items-center">
      <motion.div
        className="text-center mb-8"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{
          duration: 0.5,
          ease: [0.21, 0.47, 0.32, 0.98] as [number, number, number, number],
        }}
      >
        <h2 className="text-2xl font-semibold">Analyzing your document...</h2>
      </motion.div>

      <motion.div
        className="space-y-4 w-full max-w-4xl px-4"
        variants={container}
        initial="hidden"
        animate="visible"
      >
        {[1, 2, 3].map((i) => (
          <motion.div
            key={i}
            variants={item}
            className="rounded-lg border bg-card p-6 space-y-3"
          >
            <Skeleton className="h-6 w-3/4" />
            <Skeleton className="h-4 w-full" />
            <Skeleton className="h-4 w-5/6" />
            <div className="flex gap-2 pt-2">
              <Skeleton className="h-6 w-20" />
              <Skeleton className="h-6 w-24" />
            </div>
          </motion.div>
        ))}
      </motion.div>
    </div>
  )
}
