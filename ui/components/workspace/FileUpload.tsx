"use client"

import { useRef, useState } from "react"
import { CloudUpload, File, X, Loader2 } from "lucide-react"
import { Button } from "@/components/ui/button"
import { formatFileSize } from "@/lib/utils"
import { cn } from "@/lib/utils"

interface FileUploadProps {
  onFileSelect: (file: File) => void
  selectedFile: File | null
  onRemoveFile: () => void
  onGenerate: () => void
  isLoading: boolean
}

export function FileUpload({
  onFileSelect,
  selectedFile,
  onRemoveFile,
  onGenerate,
  isLoading,
}: FileUploadProps) {
  const [isDragging, setIsDragging] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(true)
  }

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(false)
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(false)

    const file = e.dataTransfer.files[0]
    if (file && validateFile(file)) {
      onFileSelect(file)
    }
  }

  const validateFile = (file: File): boolean => {
    const validTypes = [
      "application/pdf",
      "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
      "application/msword",
    ]
    const validExtensions = [".pdf", ".docx", ".doc"]

    const hasValidType = validTypes.includes(file.type)
    const hasValidExtension = validExtensions.some(ext =>
      file.name.toLowerCase().endsWith(ext)
    )

    if (!hasValidType && !hasValidExtension) {
      alert("Please upload a PDF or DOCX file")
      return false
    }

    return true
  }

  const handleFileInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file && validateFile(file)) {
      onFileSelect(file)
    }
  }

  const handleBrowseClick = () => {
    fileInputRef.current?.click()
  }

  return (
    <div className="flex items-center justify-center min-h-[calc(100vh-4rem)]">
      <div
        className={cn(
          "w-[400px] rounded-lg border-2 border-dashed p-8 transition-all duration-200",
          isDragging
            ? "border-primary bg-primary/5"
            : "border-gray-300 dark:border-gray-700",
          selectedFile && "border-solid"
        )}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
      >
        {!selectedFile ? (
          <div className="flex flex-col items-center text-center space-y-4">
            <CloudUpload className="h-16 w-16 text-muted-foreground" />
            <div>
              <p className="text-lg font-medium">Drag and drop your PRD here</p>
              <p className="text-sm text-muted-foreground mt-1">
                Supports PDF and DOCX files
              </p>
            </div>
            <Button variant="secondary" onClick={handleBrowseClick}>
              Browse Files
            </Button>
            <input
              ref={fileInputRef}
              type="file"
              accept=".pdf,.docx,.doc"
              className="hidden"
              onChange={handleFileInputChange}
            />
          </div>
        ) : (
          <div className="space-y-6">
            <div className="flex items-start gap-3">
              <File className="h-10 w-10 text-primary shrink-0 mt-1" />
              <div className="flex-1 min-w-0">
                <p className="font-medium truncate">{selectedFile.name}</p>
                <p className="text-sm text-muted-foreground">
                  {formatFileSize(selectedFile.size)}
                </p>
              </div>
              <Button
                variant="ghost"
                size="icon"
                className="shrink-0 h-8 w-8"
                onClick={onRemoveFile}
                disabled={isLoading}
              >
                <X className="h-4 w-4" />
                <span className="sr-only">Remove file</span>
              </Button>
            </div>
            <Button
              className="w-full"
              onClick={onGenerate}
              disabled={isLoading}
            >
              {isLoading ? (
                <>
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  Generating...
                </>
              ) : (
                "Generate Epics & Stories"
              )}
            </Button>
          </div>
        )}
      </div>
    </div>
  )
}
