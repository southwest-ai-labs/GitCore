import { defineConfig } from 'vitepress'

// https://vitepress.dev/reference/site-config
export default defineConfig({
  title: "Git-Core Protocol",
  description: "Inteligente, sofisticada pero minimalista en complejidad",
  outDir: './dist',
  ignoreDeadLinks: true,
  srcExclude: ['**/prompts/**'],
  
  themeConfig: {
    logo: '/logo.png',
    
    // https://vitepress.dev/reference/default-theme-config
    nav: [
      { text: 'Home', link: '/' },
      { text: 'Tutorials', link: '/tutorials/' },
      { text: 'How-To', link: '/how-to/' },
      { text: 'Reference', link: '/reference/' },
      { text: 'Explanation', link: '/explanation/' }
    ],

    sidebar: [
      {
        text: '📖 Tutorials',
        collapsed: false,
        items: [
          { text: 'Getting Started', link: '/tutorials/' },
          { text: 'First Issue Workflow', link: '/tutorials/first-issue' }
        ]
      },
      {
        text: '🎯 How-To Guides',
        collapsed: false,
        items: [
          { text: 'Overview', link: '/how-to/' },
          { text: 'Exporting Sessions', link: '/how-to/session-export' },
          { text: 'Setting up Automation', link: '/how-to/automation-setup' }
        ]
      },
      {
        text: '📚 Reference',
        collapsed: true,
        items: [
          { text: 'API/CLI Reference', link: '/reference/' },
          { text: 'Commit Standard', link: '/reference/commit-standard' },
          { text: 'Protocol Configuration', link: '/reference/config' }
        ]
      },
      {
        text: '💡 Explanation',
        collapsed: true,
        items: [
          { text: 'Architecture Overview', link: '/explanation/' },
          { text: 'System Philosophy', link: '/explanation/philosophy' },
          { text: 'Trust & Transparency', link: '/explanation/trust' }
        ]
      },
      {
        text: '🤖 Agent Documentation',
        collapsed: true,
        items: [
          { text: 'Agent Specs', link: '/agent-docs/' },
          { text: 'Prompt Library', link: '/agent-docs/prompts/' }
        ]
      }
    ],

    socialLinks: [
      { icon: 'github', link: 'https://github.com/iberi22/GitCore' }
    ],

    footer: {
      message: 'Released under the MIT License.',
      copyright: 'Copyright © 2025-present Git-Core Protocol'
    },

    search: {
      provider: 'local'
    }
  },

  // Premium design tweaks
  head: [
    ['link', { rel: 'icon', href: '/logo.png' }],
    ['link', { rel: 'preconnect', href: 'https://fonts.googleapis.com' }],
    ['link', { rel: 'preconnect', href: 'https://fonts.gstatic.com', crossorigin: '' }],
    ['link', { rel: 'stylesheet', href: 'https://fonts.googleapis.com/css2?family=Inter:ital,opsz,wght@0,14..32,100..900;1,14..32,100..900&family=Outfit:wght@100..900&display=swap' }]
  ]
})
