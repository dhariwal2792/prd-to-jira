"use client"

import Link from "next/link"
import { Settings, FileText } from "lucide-react"
import { Button } from "@/components/ui/button"
import { ThemeToggle } from "@/components/shared/ThemeToggle"

interface WorkspaceHeaderProps {
  onSettingsClick?: () => void
}

export function WorkspaceHeader({ onSettingsClick }: WorkspaceHeaderProps) {
  return (
    <header className="sticky top-0 z-50 w-full border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
      <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-6">
        <Link
          href="/"
          className="flex items-center space-x-2 font-semibold text-lg hover:opacity-80 transition-opacity"
        >
          <FileText className="h-5 w-5" />
          <span>PRD to Jira</span>
        </Link>

        <div className="flex items-center gap-2">
          <Button
            variant="ghost"
            size="icon"
            onClick={onSettingsClick}
          >
            <Settings className="h-5 w-5" />
            <span className="sr-only">Settings</span>
          </Button>
          <ThemeToggle />
        </div>
      </div>
    </header>
  )
}
