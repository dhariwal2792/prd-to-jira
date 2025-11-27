"use client"

import { Suspense, useEffect, useState } from "react"
import { useRouter, useSearchParams } from "next/navigation"
import { Button } from "@/components/ui/button"
import { CheckCircle2, Upload } from "lucide-react"
import { motion } from "framer-motion"

function SuccessContent() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const [mounted, setMounted] = useState(false)

  const createdEpics = searchParams.get("epics") || "0"
  const createdStories = searchParams.get("stories") || "0"

  useEffect(() => {
    setMounted(true)
  }, [])

  const handleBackToUpload = () => {
    router.push("/workspace")
  }

  if (!mounted) {
    return null
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-b from-background to-muted/20 p-4">
      <div className="max-w-md w-full text-center space-y-8">
        {/* Success Icon with Animation */}
        <motion.div
          initial={{ scale: 0, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          transition={{
            type: "spring",
            stiffness: 260,
            damping: 20,
            delay: 0.1,
          }}
          className="flex justify-center"
        >
          <motion.div
            animate={{
              scale: [1, 1.1, 1],
            }}
            transition={{
              duration: 2,
              repeat: Infinity,
              repeatType: "reverse",
            }}
          >
            <CheckCircle2 className="h-24 w-24 text-green-500" strokeWidth={1.5} />
          </motion.div>
        </motion.div>

        {/* Success Message */}
        <motion.div
          initial={{ y: 20, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ delay: 0.3 }}
          className="space-y-4"
        >
          <h1 className="text-4xl font-bold text-foreground">
            Successfully Pushed to Jira!
          </h1>
          <p className="text-lg text-muted-foreground">
            Your epics and stories have been created in Jira
          </p>
        </motion.div>

        {/* Stats */}
        <motion.div
          initial={{ y: 20, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ delay: 0.5 }}
          className="grid grid-cols-2 gap-4 max-w-xs mx-auto"
        >
          <div className="bg-card border rounded-lg p-4">
            <div className="text-3xl font-bold text-primary">{createdEpics}</div>
            <div className="text-sm text-muted-foreground mt-1">
              {parseInt(createdEpics) === 1 ? "Epic" : "Epics"}
            </div>
          </div>
          <div className="bg-card border rounded-lg p-4">
            <div className="text-3xl font-bold text-primary">{createdStories}</div>
            <div className="text-sm text-muted-foreground mt-1">
              {parseInt(createdStories) === 1 ? "Story" : "Stories"}
            </div>
          </div>
        </motion.div>

        {/* Action Button */}
        <motion.div
          initial={{ y: 20, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ delay: 0.7 }}
        >
          <Button
            onClick={handleBackToUpload}
            size="lg"
            className="gap-2 px-8"
          >
            <Upload className="h-5 w-5" />
            Upload New Document
          </Button>
        </motion.div>

        {/* Confetti Effect (Optional Enhancement) */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.2 }}
          className="absolute inset-0 pointer-events-none overflow-hidden"
        >
          {[...Array(20)].map((_, i) => (
            <motion.div
              key={i}
              className="absolute w-2 h-2 bg-primary/30 rounded-full"
              initial={{
                x: "50%",
                y: "50%",
                opacity: 1,
              }}
              animate={{
                x: `${Math.random() * 100}%`,
                y: `${Math.random() * 100}%`,
                opacity: 0,
              }}
              transition={{
                duration: 2 + Math.random() * 2,
                delay: Math.random() * 0.5,
              }}
            />
          ))}
        </motion.div>
      </div>
    </div>
  )
}

export default function SuccessPage() {
  return (
    <Suspense fallback={<div className="min-h-screen flex items-center justify-center">Loading...</div>}>
      <SuccessContent />
    </Suspense>
  )
}
