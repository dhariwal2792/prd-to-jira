"use client"

import { useState } from "react"
import { useRouter } from "next/navigation"
import { WorkspaceHeader } from "@/components/workspace/WorkspaceHeader"
import { FileUpload } from "@/components/workspace/FileUpload"
import { LoadingState } from "@/components/workspace/LoadingState"
import { EpicList } from "@/components/workspace/EpicList"
import { BottomBar } from "@/components/workspace/BottomBar"
import { Button } from "@/components/ui/button"
import { ArrowLeft } from "lucide-react"
import type { Epic, Story } from "@/lib/types"
import { generateEpicsFromPRDReal, createInJira, getCurrentSessionId } from "@/lib/mock-api"
import { SettingsModal } from "@/components/settings/SettingsModal"
import { AddEpicModal } from "@/components/workspace/AddEpicModal"
import { AddStoryModal } from "@/components/workspace/AddStoryModal"
import { useSettings } from "@/hooks/useSettings"
import { useToast } from "@/hooks/use-toast"

export default function WorkspacePage() {
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [isPushing, setIsPushing] = useState(false)
  const [epics, setEpics] = useState<Epic[]>([])
  const [uploadedFileName, setUploadedFileName] = useState("")
  const [settingsOpen, setSettingsOpen] = useState(false)
  const [addEpicModalOpen, setAddEpicModalOpen] = useState(false)
  const [addStoryModalOpen, setAddStoryModalOpen] = useState(false)
  const [addStoryTargetEpicId, setAddStoryTargetEpicId] = useState<string | null>(null)

  const { settings, saveSettings, clearSettings, isConfigured } = useSettings()
  const { toast } = useToast()
  const router = useRouter()

  const handleFileSelect = (file: File) => {
    setSelectedFile(file)
  }

  const handleRemoveFile = () => {
    setSelectedFile(null)
  }

  const handleGenerate = async () => {
    if (!selectedFile) return

    setIsLoading(true)
    setUploadedFileName(selectedFile.name)

    try {
      const response = await generateEpicsFromPRDReal(selectedFile)
      if (response.success) {
        setEpics(response.epics)
        const sessionId = getCurrentSessionId()
        console.log('Session ID stored:', sessionId)
        toast({
          title: "Success",
          description: "Epics generated successfully",
          variant: "success",
        })
      } else {
        toast({
          title: "Error",
          description: response.error || "Failed to generate epics",
          variant: "error",
        })
      }
    } catch (error) {
      console.error('Error generating epics:', error)
      toast({
        title: "Error",
        description: "An unexpected error occurred",
        variant: "error",
      })
    } finally {
      setIsLoading(false)
    }
  }

  const handleUpdateEpic = (updatedEpic: Epic) => {
    setEpics(epics.map(epic => epic.id === updatedEpic.id ? updatedEpic : epic))
  }

  const handleDeleteEpic = (epicId: string) => {
    setEpics(epics.filter(epic => epic.id !== epicId))
  }

  const handleAddStory = (epicId: string) => {
    setAddStoryTargetEpicId(epicId)
    setAddStoryModalOpen(true)
  }

  const handleAddStoryConfirm = (story: Omit<Story, "id" | "order" | "epicId">) => {
    if (!addStoryTargetEpicId) return

    const newStory: Story = {
      ...story,
      id: `story-${Date.now()}`,
      epicId: addStoryTargetEpicId,
      order: epics.find(e => e.id === addStoryTargetEpicId)?.stories.length || 0,
    }

    setEpics(epics.map(epic =>
      epic.id === addStoryTargetEpicId
        ? { ...epic, stories: [...epic.stories, newStory] }
        : epic
    ))

    toast({
      title: "Story added",
      description: `Added "${newStory.title}" to epic`,
      variant: "success",
    })
  }

  const handleUpdateStory = (updatedStory: Story) => {
    setEpics(epics.map(epic => ({
      ...epic,
      stories: epic.stories.map(story =>
        story.id === updatedStory.id ? updatedStory : story
      )
    })))
  }

  const handleDeleteStory = (storyId: string) => {
    setEpics(epics.map(epic => ({
      ...epic,
      stories: epic.stories.filter(story => story.id !== storyId)
    })))
    toast({
      description: "Story deleted",
    })
  }

  const handleAddEpic = (epic: Omit<Epic, "id" | "order" | "stories">) => {
    const newEpic: Epic = {
      ...epic,
      id: `epic-${Date.now()}`,
      order: epics.length,
      stories: [],
    }
    setEpics([...epics, newEpic])
    toast({
      title: "Epic added",
      description: `Added "${newEpic.title}"`,
      variant: "success",
    })
  }

  const handleReorderEpics = (reorderedEpics: Epic[]) => {
    setEpics(reorderedEpics)
  }

  const handleReorderStories = (epicId: string, reorderedStories: Story[]) => {
    setEpics(epics.map(epic =>
      epic.id === epicId ? { ...epic, stories: reorderedStories } : epic
    ))
  }

  const handlePushToJira = async () => {
    setIsPushing(true)
    try {
      const response = await createInJira(epics)
      if (response.success) {
        // Navigate to success page with stats
        router.push(`/success?epics=${response.createdEpics}&stories=${response.createdStories}`)

        // Clear workspace state after navigation (to prevent flash of upload UI)
        // This ensures if user navigates back, they see a clean workspace
        setTimeout(() => {
          setEpics([])
          setSelectedFile(null)
          setUploadedFileName("")
          setIsPushing(false)
        }, 100)
      } else {
        toast({
          title: "Error",
          description: response.error || "Failed to push to Jira",
          variant: "error",
        })
        setIsPushing(false)
      }
    } catch (error) {
      console.error('Error pushing to Jira:', error)
      toast({
        title: "Error",
        description: "An unexpected error occurred",
        variant: "error",
      })
      setIsPushing(false)
    }
  }

  const handleSaveSettings = (newSettings: typeof settings) => {
    saveSettings(newSettings)
    toast({
      title: "Settings saved",
      description: "Your Jira settings have been saved",
      variant: "success",
    })
  }

  const handleClearSettings = () => {
    clearSettings()
    toast({
      description: "Settings cleared",
    })
  }

  const handleUploadNew = () => {
    setEpics([])
    setSelectedFile(null)
    setUploadedFileName("")
  }

  return (
    <div className="min-h-screen flex flex-col">
      <WorkspaceHeader onSettingsClick={() => setSettingsOpen(true)} />
      <main className="flex-1">
        {isLoading ? (
          <LoadingState />
        ) : epics.length === 0 ? (
          <FileUpload
            onFileSelect={handleFileSelect}
            selectedFile={selectedFile}
            onRemoveFile={handleRemoveFile}
            onGenerate={handleGenerate}
            isLoading={isLoading}
          />
        ) : (
          <div className="pb-24">
            {/* Top Bar */}
            <div className="border-b border-gray-200 dark:border-gray-800 bg-white dark:bg-[#18181b]">
              <div className="mx-auto max-w-7xl px-6 py-4">
                <div className="flex items-center justify-between">
                  <Button
                    variant="ghost"
                    onClick={handleUploadNew}
                    className="gap-2"
                  >
                    <ArrowLeft className="h-4 w-4" />
                    Upload new document
                  </Button>
                  <span className="text-sm text-muted-foreground">
                    {uploadedFileName}
                  </span>
                </div>
              </div>
            </div>

            {/* Epic List */}
            <div className="mx-auto max-w-7xl px-6 py-8">
              {epics.length === 0 ? (
                <div className="text-center py-12">
                  <p className="text-muted-foreground mb-4">No epics yet</p>
                  <Button onClick={() => setAddEpicModalOpen(true)}>
                    Add Epic
                  </Button>
                </div>
              ) : (
                <EpicList
                  epics={epics}
                  onUpdateEpic={handleUpdateEpic}
                  onDeleteEpic={handleDeleteEpic}
                  onAddStory={handleAddStory}
                  onUpdateStory={handleUpdateStory}
                  onDeleteStory={handleDeleteStory}
                  onReorderEpics={handleReorderEpics}
                  onReorderStories={handleReorderStories}
                />
              )}
            </div>
          </div>
        )}
      </main>
      {epics.length > 0 && (
        <BottomBar
          epics={epics}
          onAddEpic={() => setAddEpicModalOpen(true)}
          onPushToJira={handlePushToJira}
          isPushing={isPushing}
        />
      )}

      {/* Modals */}
      <SettingsModal
        open={settingsOpen}
        onOpenChange={setSettingsOpen}
        initialSettings={settings}
        onSave={handleSaveSettings}
        onClear={handleClearSettings}
      />
      <AddEpicModal
        open={addEpicModalOpen}
        onOpenChange={setAddEpicModalOpen}
        onAdd={handleAddEpic}
      />
      <AddStoryModal
        open={addStoryModalOpen}
        onOpenChange={setAddStoryModalOpen}
        onAdd={handleAddStoryConfirm}
      />
    </div>
  )
}
