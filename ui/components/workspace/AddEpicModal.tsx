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
import { Epic, Priority } from "@/lib/types";

interface AddEpicModalProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onAdd: (epic: Omit<Epic, "id" | "order" | "stories">) => void;
}

export function AddEpicModal({ open, onOpenChange, onAdd }: AddEpicModalProps) {
  const [formData, setFormData] = useState({
    title: "",
    description: "",
    priority: "medium" as Priority,
    labels: "",
  });

  useEffect(() => {
    if (open) {
      setFormData({
        title: "",
        description: "",
        priority: "medium",
        labels: "",
      });
    }
  }, [open]);

  const handleAdd = () => {
    if (!formData.title.trim()) return;

    onAdd({
      title: formData.title,
      description: formData.description,
      priority: formData.priority,
      labels: formData.labels
        .split(",")
        .map((l) => l.trim())
        .filter(Boolean),
    });
    onOpenChange(false);
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-[525px]">
        <DialogHeader>
          <DialogTitle>Add New Epic</DialogTitle>
          <DialogDescription>
            Create a new epic for your project.
          </DialogDescription>
        </DialogHeader>
        <div className="grid gap-4 py-4">
          <div className="grid gap-2">
            <Label htmlFor="epic-title">Title *</Label>
            <Input
              id="epic-title"
              placeholder="Epic title"
              value={formData.title}
              onChange={(e) =>
                setFormData({ ...formData, title: e.target.value })
              }
              autoFocus
            />
          </div>
          <div className="grid gap-2">
            <Label htmlFor="epic-description">Description</Label>
            <Textarea
              id="epic-description"
              placeholder="Epic description"
              value={formData.description}
              onChange={(e) =>
                setFormData({ ...formData, description: e.target.value })
              }
              rows={3}
            />
          </div>
          <div className="grid gap-2">
            <Label htmlFor="epic-priority">Priority</Label>
            <Select
              value={formData.priority}
              onValueChange={(value: Priority) =>
                setFormData({ ...formData, priority: value })
              }
            >
              <SelectTrigger id="epic-priority">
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
          <div className="grid gap-2">
            <Label htmlFor="epic-labels">Labels</Label>
            <Input
              id="epic-labels"
              placeholder="feature, backend, api (comma-separated)"
              value={formData.labels}
              onChange={(e) =>
                setFormData({ ...formData, labels: e.target.value })
              }
            />
          </div>
        </div>
        <DialogFooter>
          <Button variant="outline" onClick={() => onOpenChange(false)}>
            Cancel
          </Button>
          <Button onClick={handleAdd} disabled={!formData.title.trim()}>
            Add Epic
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
