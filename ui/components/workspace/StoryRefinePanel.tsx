'use client';

import { Story } from '@/lib/types';
import {
  Sheet,
  SheetContent,
  SheetHeader,
  SheetTitle,
  SheetDescription,
  SheetFooter,
} from '@/components/ui/sheet';
import { Badge } from '@/components/ui/badge';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { Send, Sparkles, Loader2 } from 'lucide-react';
import { useState } from 'react';
import { getSessionId } from '@/lib/api-mapper';
import { useToast } from '@/hooks/use-toast';

interface StoryRefinePanelProps {
  story: Story | null;
  epicIndex: number;
  storyIndex: number;
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onSave: (updatedStory: Story) => void;
}

export function StoryRefinePanel({ story, epicIndex, storyIndex, open, onOpenChange, onSave }: StoryRefinePanelProps) {
  const [message, setMessage] = useState('');
  const [messages, setMessages] = useState<Array<{ role: 'user' | 'ai'; content: string }>>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [refinedStory, setRefinedStory] = useState<Story | null>(null);
  const [apiResponseData, setApiResponseData] = useState<any>(null);
  const { toast } = useToast();

  const handleSendMessage = async () => {
    if (!message.trim() || !story) return;

    const sessionId = getSessionId();
    if (!sessionId) {
      toast({
        title: 'Error',
        description: 'No session ID found. Please generate epics first.',
        variant: 'error',
      });
      return;
    }

    const userMessage = message.trim();
    setMessages((prev) => [...prev, { role: 'user', content: userMessage }]);
    setMessage('');
    setIsLoading(true);

    try {
      const apiUrl = process.env.NEXT_PUBLIC_API_HOST
        ? `${process.env.NEXT_PUBLIC_API_HOST}/api/story/enhance`
        : 'http://localhost:5001/api/story/enhance';

      const response = await fetch(apiUrl, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          session_id: sessionId,
          epic_index: epicIndex,
          story_index: storyIndex,
          action: 'refine',
          message: userMessage,
        }),
      });

      if (!response.ok) {
        throw new Error(`API request failed: ${response.statusText}`);
      }

      const data = await response.json();

      // API returns enhancement object with refined story
      if (data.success && data.enhancement) {
        const enhancement = data.enhancement;
        const updated: Story = {
          ...story,
          title: enhancement.title || story.title,
          description: enhancement.description || story.description,
          acceptanceCriteria: enhancement.acceptance_criteria || story.acceptanceCriteria,
          storyPoints: enhancement.story_points || story.storyPoints,
          priority: enhancement.priority?.toLowerCase() || story.priority,
        };

        setRefinedStory(updated);
        setApiResponseData(data); // Store full API response for accept call

        // Use changes_made field from API as AI response
        const aiMessage = data.enhancement.changes_made
          ? `✓ Story refined successfully!\n\n${data.enhancement.changes_made}`
          : 'Story has been refined based on your request.';

        setMessages((prev) => [
          ...prev,
          { role: 'ai', content: aiMessage },
        ]);
      } else {
        throw new Error(data.error || 'Failed to refine story');
      }
    } catch (error) {
      console.error('Error calling AI API:', error);
      toast({
        title: 'Error',
        description: error instanceof Error ? error.message : 'Failed to refine story',
        variant: 'error',
      });
      setMessages((prev) => [
        ...prev,
        { role: 'ai', content: 'Sorry, I encountered an error processing your request.' },
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey && !isLoading) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const handleSave = async () => {
    if (!refinedStory || !apiResponseData) return;

    const sessionId = getSessionId();
    if (!sessionId) {
      toast({
        title: 'Error',
        description: 'No session ID found.',
        variant: 'error',
      });
      return;
    }

    setIsSaving(true);

    try {
      const acceptUrl = process.env.NEXT_PUBLIC_API_HOST
        ? `${process.env.NEXT_PUBLIC_API_HOST}/api/story/accept`
        : 'http://localhost:5001/api/story/accept';

      const response = await fetch(acceptUrl, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          session_id: sessionId,
          epic_index: epicIndex,
          story_index: storyIndex,
          current_story: apiResponseData.current_story,
        }),
      });

      if (!response.ok) {
        throw new Error(`Accept API request failed: ${response.statusText}`);
      }

      const data = await response.json();

      if (data.success) {
        // Update the story in the UI
        onSave(refinedStory);
        toast({
          title: 'Success',
          description: 'Story has been updated with AI refinements.',
          variant: 'success',
        });
        handleClose();
      } else {
        throw new Error(data.error || 'Failed to accept story changes');
      }
    } catch (error) {
      console.error('Error accepting story changes:', error);
      toast({
        title: 'Error',
        description: error instanceof Error ? error.message : 'Failed to save story changes',
        variant: 'error',
      });
    } finally {
      setIsSaving(false);
    }
  };

  const handleCancel = () => {
    handleClose();
  };

  const handleClose = () => {
    setMessages([]);
    setRefinedStory(null);
    setApiResponseData(null);
    setMessage('');
    onOpenChange(false);
  };

  if (!story) return null;

  const displayStory = refinedStory || story;

  return (
    <Sheet open={open} onOpenChange={handleClose}>
      <SheetContent className="w-full sm:max-w-2xl flex flex-col h-full">
        <SheetHeader className="flex-shrink-0">
          <div className="flex items-center gap-2">
            <Sparkles className="h-5 w-5 text-primary" />
            <SheetTitle>Refine with AI</SheetTitle>
          </div>
          <SheetDescription>
            Get AI assistance to improve and refine your user story
          </SheetDescription>
        </SheetHeader>

        {/* Scrollable Content Area */}
        <div className="flex-1 overflow-y-auto mt-6 space-y-6 min-h-0">
          {/* Story Details */}
          <div className="space-y-4">
            {refinedStory && (
              <div className="bg-primary/10 border border-primary/20 rounded-lg p-3 mb-4">
                <p className="text-sm font-medium text-primary flex items-center gap-2">
                  <Sparkles className="h-4 w-4" />
                  Story has been refined - Click Save to apply changes
                </p>
              </div>
            )}

            <div>
              <h3 className="text-sm font-medium text-muted-foreground mb-2">Story Title</h3>
              <p className="text-base font-semibold">{displayStory.title}</p>
              {refinedStory && refinedStory.title !== story.title && (
                <p className="text-sm text-muted-foreground line-through mt-1">
                  Previous: {story.title}
                </p>
              )}
            </div>

            <div>
              <h3 className="text-sm font-medium text-muted-foreground mb-2">Description</h3>
              <p className="text-sm text-foreground/80 whitespace-pre-wrap">
                {displayStory.description || 'No description provided'}
              </p>
              {refinedStory && refinedStory.description !== story.description && (
                <p className="text-sm text-muted-foreground line-through mt-2 whitespace-pre-wrap">
                  Previous: {story.description}
                </p>
              )}
            </div>

            <div className="flex gap-4">
              <div>
                <h3 className="text-sm font-medium text-muted-foreground mb-2">Story Points</h3>
                <Badge variant="outline">{displayStory.storyPoints}</Badge>
              </div>
              <div>
                <h3 className="text-sm font-medium text-muted-foreground mb-2">Priority</h3>
                <Badge
                  variant={
                    displayStory.priority === 'high'
                      ? 'destructive'
                      : displayStory.priority === 'medium'
                      ? 'default'
                      : 'secondary'
                  }
                >
                  {displayStory.priority}
                </Badge>
              </div>
            </div>

            <div>
              <h3 className="text-sm font-medium text-muted-foreground mb-2">Acceptance Criteria</h3>
              {displayStory.acceptanceCriteria.length > 0 ? (
                <ul className="list-disc list-inside space-y-1">
                  {displayStory.acceptanceCriteria.map((criterion, index) => (
                    <li key={index} className="text-sm text-foreground/80">
                      {criterion}
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-sm text-muted-foreground italic">No acceptance criteria defined</p>
              )}
              {refinedStory && JSON.stringify(refinedStory.acceptanceCriteria) !== JSON.stringify(story.acceptanceCriteria) && (
                <div className="mt-2">
                  <p className="text-xs text-muted-foreground mb-1">Previous criteria:</p>
                  <ul className="list-disc list-inside space-y-1">
                    {story.acceptanceCriteria.map((criterion, index) => (
                      <li key={index} className="text-sm text-muted-foreground line-through">
                        {criterion}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          </div>

          <div className="border-t pt-4">
            <h3 className="text-sm font-medium mb-3">AI Conversation</h3>

            {/* Messages */}
            <div className="space-y-3 mb-4 min-h-[200px]">
              {messages.length === 0 ? (
                <div className="text-center text-sm text-muted-foreground py-8">
                  <Sparkles className="h-8 w-8 mx-auto mb-2 opacity-50" />
                  <p>Ask AI to help refine your story</p>
                  <p className="text-xs mt-1">Try: "Make the acceptance criteria more specific"</p>
                </div>
              ) : (
                messages.map((msg, index) => (
                  <div
                    key={index}
                    className={`p-3 rounded-lg ${
                      msg.role === 'user'
                        ? 'bg-primary text-primary-foreground ml-8'
                        : 'bg-muted mr-8'
                    }`}
                  >
                    <p className="text-sm">{msg.content}</p>
                  </div>
                ))
              )}
              {isLoading && (
                <div className="flex items-center gap-2 text-muted-foreground">
                  <Loader2 className="h-4 w-4 animate-spin" />
                  <p className="text-sm">AI is thinking...</p>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Sticky Input Box */}
        <div className="flex-shrink-0 border-t bg-background pt-4 pb-2">
          <div className="flex gap-2">
            <Input
              placeholder="Ask AI to refine this story..."
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              onKeyPress={handleKeyPress}
              disabled={isLoading}
              className="flex-1"
            />
            <Button onClick={handleSendMessage} size="icon" disabled={isLoading || !message.trim()}>
              {isLoading ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Send className="h-4 w-4" />
              )}
            </Button>
          </div>
        </div>

        {/* Sticky Footer with Save/Cancel buttons */}
        <SheetFooter className="flex-shrink-0 border-t bg-background pt-4 pb-2">
          <Button variant="outline" onClick={handleCancel} disabled={isSaving}>
            Cancel
          </Button>
          <Button onClick={handleSave} disabled={!refinedStory || isSaving}>
            {isSaving ? (
              <>
                <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                Saving...
              </>
            ) : (
              'Save Changes'
            )}
          </Button>
        </SheetFooter>
      </SheetContent>
    </Sheet>
  );
}
