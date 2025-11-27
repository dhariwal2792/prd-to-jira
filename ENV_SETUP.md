# Environment Variables Setup Guide

## Quick Setup

1. **Copy the example file:**
   ```bash
   cd ui
   cp .env.example .env.local
   ```

2. **Edit `.env.local` with your Jira credentials:**
   ```bash
   # Open in your editor
   nano .env.local
   # or
   code .env.local
   ```

3. **Fill in your Jira details:**
   ```env
   NEXT_PUBLIC_JIRA_BASE_URL=https://yourcompany.atlassian.net
   NEXT_PUBLIC_JIRA_PROJECT_KEY=PROJ
   JIRA_USER_EMAIL=your-email@example.com
   JIRA_API_TOKEN=your-api-token-here
   ```

4. **Restart your dev server:**
   ```bash
   npm run dev
   ```

## Getting Your Jira API Token

1. Go to https://id.atlassian.com/manage-profile/security/api-tokens
2. Click **Create API token**
3. Give it a name (e.g., "PRD to Jira Integration")
4. Copy the token immediately (you won't see it again!)
5. Paste it into your `.env.local` file

## Environment Variables Explained

| Variable | Description | Example | Public? |
|----------|-------------|---------|---------|
| `NEXT_PUBLIC_JIRA_BASE_URL` | Your Jira instance URL (no trailing slash) | `https://yourcompany.atlassian.net` | Yes |
| `NEXT_PUBLIC_JIRA_PROJECT_KEY` | Your Jira project key | `PROJ` | Yes |
| `JIRA_USER_EMAIL` | Your Atlassian account email | `you@example.com` | No |
| `JIRA_API_TOKEN` | Your Jira API token | `ATATT3xFfGF0...` | No |

**Note:** Variables prefixed with `NEXT_PUBLIC_` are exposed to the browser. Sensitive values like `JIRA_API_TOKEN` and `JIRA_USER_EMAIL` are server-side only.

## Security Benefits

✅ **No localStorage** - Credentials never stored in the browser  
✅ **Server-side only** - API token and email only accessible on the server  
✅ **Git ignored** - `.env.local` is automatically ignored by git  
✅ **Environment-specific** - Different settings for dev/staging/prod  

## Troubleshooting

### "Missing required Jira environment variables"
- Make sure `.env.local` exists in the `ui/` directory
- Check that all 4 variables are set
- Restart your dev server after changing `.env.local`

### Changes not taking effect
- Restart the Next.js dev server (`npm run dev`)
- Clear browser cache if needed

### API token not working
- Generate a new token at https://id.atlassian.com
- Make sure there are no extra spaces in the `.env.local` file
- Verify your email matches your Atlassian account

## Production Deployment

For production (Netlify, Vercel, etc.):

1. Add environment variables in your hosting platform's dashboard
2. Use the same variable names as in `.env.example`
3. Never commit `.env.local` to git
