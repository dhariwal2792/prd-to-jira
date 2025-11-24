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
import { JiraSettings } from "@/hooks/useSettings";

interface SettingsModalProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  initialSettings: JiraSettings;
  onSave: (settings: JiraSettings) => void;
  onClear: () => void;
}

export function SettingsModal({
  open,
  onOpenChange,
  initialSettings,
  onSave,
  onClear,
}: SettingsModalProps) {
  const [formData, setFormData] = useState<JiraSettings>(initialSettings);

  useEffect(() => {
    setFormData(initialSettings);
  }, [initialSettings, open]);

  const handleSave = () => {
    onSave(formData);
    onOpenChange(false);
  };

  const handleClear = () => {
    onClear();
    setFormData({
      baseUrl: "",
      projectKey: "",
      apiToken: "",
      userEmail: "",
    });
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-[525px]">
        <DialogHeader>
          <DialogTitle>Jira Settings</DialogTitle>
          <DialogDescription>
            Configure your Jira connection settings. Your credentials are stored
            locally and never sent to our servers.
          </DialogDescription>
        </DialogHeader>
        <div className="grid gap-4 py-4">
          <div className="grid gap-2">
            <Label htmlFor="baseUrl">Jira Base URL</Label>
            <Input
              id="baseUrl"
              placeholder="https://yourcompany.atlassian.net"
              value={formData.baseUrl}
              onChange={(e) =>
                setFormData({ ...formData, baseUrl: e.target.value })
              }
            />
          </div>
          <div className="grid gap-2">
            <Label htmlFor="projectKey">Project Key</Label>
            <Input
              id="projectKey"
              placeholder="PROJ"
              value={formData.projectKey}
              onChange={(e) =>
                setFormData({ ...formData, projectKey: e.target.value })
              }
            />
          </div>
          <div className="grid gap-2">
            <Label htmlFor="userEmail">User Email</Label>
            <Input
              id="userEmail"
              type="email"
              placeholder="your.email@company.com"
              value={formData.userEmail}
              onChange={(e) =>
                setFormData({ ...formData, userEmail: e.target.value })
              }
            />
          </div>
          <div className="grid gap-2">
            <Label htmlFor="apiToken">API Token</Label>
            <Input
              id="apiToken"
              type="password"
              placeholder="Your Jira API token"
              value={formData.apiToken}
              onChange={(e) =>
                setFormData({ ...formData, apiToken: e.target.value })
              }
            />
          </div>
          <p className="text-sm text-muted-foreground">
            Note: Your credentials are stored locally and never sent to our
            servers.
          </p>
        </div>
        <DialogFooter className="flex-col sm:flex-row gap-2">
          <Button variant="outline" onClick={handleClear} className="w-full sm:w-auto">
            Clear All
          </Button>
          <div className="flex gap-2 w-full sm:w-auto">
            <Button
              variant="outline"
              onClick={() => onOpenChange(false)}
              className="flex-1 sm:flex-initial"
            >
              Cancel
            </Button>
            <Button onClick={handleSave} className="flex-1 sm:flex-initial">
              Save
            </Button>
          </div>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
