import { defineConfig } from 'vitepress'

const repository = 'https://github.com/onekintaro/wetter-alarm'

export default defineConfig({
  title: 'Wetter-Alarm',
  description: 'Swiss weather and severe weather alerts for Home Assistant',
  base: '/wetter-alarm/',
  lang: 'en',
  srcExclude: ['README.md'],
  themeConfig: {
    logo: '/logo.png',
    nav: [
      { text: 'Guide', link: '/installation' },
      { text: 'POI directory', link: '/pois' },
      { text: 'Releases', link: repository + '/releases' },
      { text: 'Official service', link: 'https://wetteralarm.ch/' },
    ],
    sidebar: [
      {
        text: 'Getting started',
        items: [
          { text: 'Installation & updates', link: '/installation' },
          { text: 'Configuration', link: '/configuration' },
          { text: 'Find a POI', link: '/pois' },
        ],
      },
      {
        text: 'Using the integration',
        items: [
          { text: 'Entities & alerts', link: '/entities' },
          { text: 'Automations', link: '/automations' },
          { text: 'Troubleshooting', link: '/troubleshooting' },
        ],
      },
      {
        text: 'Project',
        items: [
          { text: 'Development', link: '/development' },
          { text: '0.6.0 preview', link: '/preview' },
          { text: 'Beta 1 reference', link: '/beta-1' },
          { text: 'API and data', link: '/api' },
          { text: 'Credits & links', link: '/credits' },
          { text: 'Changelog', link: repository + '/blob/main/CHANGELOG.md' },
        ],
      },
    ],
    search: { provider: 'local' },
    socialLinks: [{ icon: 'github', link: repository }],
    footer: {
      message: 'Independent community integration. Not an official Wetter-Alarm product.',
      copyright: 'Released under the MIT License.',
    },
  },
})
