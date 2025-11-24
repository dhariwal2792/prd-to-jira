"use client";

import { useState, useEffect } from "react";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Story, Priority, StoryPoints } from "@/lib/types";

interface AddStoryModalProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onAdd: (story: Omit<Story, "id" | "order" | "epicId">) => void;
}

export function AddStoryModal({
  open,
  onOpenChange,
  onAdd,
}: AddStoryModalProps) {
  const [formData, setFormData] = useState({
    title: "",
    description: "",
    storyPoints: 3 as StoryPoints,
    priority: "medium" as Priority,
    acceptanceCriteria: "",
  });

  useEffect(() => {
    if (open) {
      setFormData({
        title: "",
        description: "",
        storyPoints: 3,
        priority: "medium",
        acceptanceCriteria: "",
      });
    }
  }, [open]);

  const handleAdd = () => {
    if (!formData.title.trim()) return;

    onAdd({
      title: formData.title,
      description: formData.description,
      storyPoints: formData.storyPoints,
      priority: formData.priority,
      acceptanceCriteria: formData.acceptanceCriteria
        .split("\n")
        .map((line) => line.trim())
        .filter(Boolean),
    });
    onOpenChange(false);
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-[525px]">
        <DialogHeader>
          <DialogTitle>Add New Story</DialogTitle>
          <DialogDescription>
            Create a new user story for this epic.
          </DialogDescription>
        </DialogHeader>
        <div className="grid gap-4 py-4">
          <div className="grid gap-2">
            <Label htmlFor="story-title">Title *</Label>
            <Input
              id="story-title"
              placeholder="Story title"
              value={formData.title}
              onChange={(e) =>
                setFormData({ ...formData, title: e.target.value })
              }
              autoFocus
            />
          </div>
          <div className="grid gap-2">
            <Label htmlFor="story-description">Description</Label>
            <Textarea
              id="story-description"
              placeholder="Story description"
              value={formData.description}
              onChange={(e) =>
                setFormData({ ...formData, description: e.target.value })
              }
              rows={3}
            />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div className="grid gap-2">
              <Label htmlFor="story-points">Story Points</Label>
              <Select
                value={formData.storyPoints.toString()}
                onValueChange={(value) =>
                  setFormData({
                    ...formData,
                    storyPoints: parseInt(value) as StoryPoints,
                  })
                }
              >
                <SelectTrigger id="story-points">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="1">1</SelectItem>
                  <SelectItem value="2">2</SelectItem>
                  <SelectItem value="3">3</SelectItem>
                  <SelectItem value="5">5</SelectItem>
                  <SelectItem value="8">8</SelectItem>
                  <SelectItem value="13">13</SelectItem>
                  <SelectItem value="21">21</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div className="grid gap-2">
              <Label htmlFor="story-priority">Priority</Label>
              <Select
                value={formData.priority}
                onValueChange={(value: Priority) =>
                  setFormData({ ...formData, priority: value })
                }
              >
                <SelectTrigger id="story-priority">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="low">Low</SelectItem>
                  <SelectItem value="medium">Medium</SelectItem>
                  <SelectItem value="high">High</SelectItem>
                  <SelectItem value="critical">Critical</SelectItem>
                </SelectContent>
              </Select>
            </div>
          </div>
          <div className="grid gap-2">
            <Label htmlFor="story-criteria">Acceptance Criteria</Label>
            <Textarea
              id="story-criteria"
              placeholder="One criterion per line"
              value={formData.acceptanceCriteria}
              onChange={(e) =>
                setFormData({ ...formData, acceptanceCriteria: e.target.value })
              }
              rows={4}
            />
            <p className="text-xs text-muted-foreground">
              Enter one acceptance criterion per line
            </p>
          </div>
        </div>
        <DialogFooter>
          <Button variant="outline" onClick={() => onOpenChange(false)}>
            Cancel
          </Button>
          <Button onClick={handleAdd} disabled={!formData.title.trim()}>
            Add Story
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
