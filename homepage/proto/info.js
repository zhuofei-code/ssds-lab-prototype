// Card texts shared by the desktop homepage (home.js) and the phone homepage (m.js), so both say the same thing.
// All text is placeholder. 'soon:X' = not built yet (shows a notice); 'lift' = lift the block; 'demo' = the Decipher Tower 3D demo.
window.SSDS = {
  DEMO: '../../games/decipher-tower/dist/decipher-tower-3d.html',
  UNDER_KEYS: ['scrapers', 'pipelines', 'datasets', 'toolkit'],
  INFO: {
    games: ['Games', 'Small code games for seminars. Start with Decipher Tower: open each door with one line of Python.',
            [['Play the Decipher Tower demo', 'demo', 1], ['All games', 'soon:The Games page', 0]]],
    events: ['Events', 'Talks, seminars and game nights, run by students and staff. Each one keeps its slides and code on its page afterwards.',
             [['See what’s on', 'gh-events.html', 1], ['Propose a talk', 'soon:The talk form', 0]]],
    data: ['Data', 'Charts and datasets made by students. Each chart links to the notebook that drew it.',
           [['See the charts', 'gh-data.html', 1], ['Get a dataset', 'gh-data.html', 0]]],
    blogs: ['Blogs', 'Students write up what they found: the method, what went wrong, and the code.',
            [['Read the latest', 'gh-blogs.html', 1], ['Write a post', 'soon:The post editor', 0]]],
    people: ['People', 'Students and staff who build the city. Each profile lists what that person has added.',
             [['Meet everyone', 'gh-people.html', 1], ['Make your profile', 'soon:Profiles', 0]]],
    hatch: ['Machine room', 'The code and data under the city: scrapers, pipelines, datasets and the toolkit.',
            [['Lift the block', 'lift', 1], ['Open the code', 'gh-machine.html', 0]]],
    nextgame: ['The next game', 'Vote on what we build next. Students send the ideas.', [['See the ideas', 'soon:The vote page', 1]]],
    scrapers: ['Scrapers', 'Each cable is a scraper or tracker a student wrote. Its page says what it collects, how often it runs, and the ethics approval it runs under.',
               [['Browse the scrapers', 'gh-machine.html', 1], ['Write your first one', 'gh-machine.html', 0]]],
    pipelines: ['Pipelines', 'Steps that turn raw pages into tidy tables. Each step is checked before the next one runs.', [['See the pipelines', 'gh-machine.html', 1]]],
    datasets: ['Datasets', 'Snapshots you can download. Each one has a data note: what was collected, when, and what was left out.', [['Browse the datasets', 'gh-machine.html', 1]]],
    toolkit: ['Toolkit', 'Set-up guides and small helper functions. Install once, use for three years.', [['Open the toolkit', 'gh-machine.html', 1]]],
  },
  PRIMARY: { games: 'soon-games', events: 'gh-events.html', data: 'gh-data.html', blogs: 'gh-blogs.html', people: 'gh-people.html',
                    hatch: 'lift', nextgame: 'soon:The vote page', scrapers: 'gh-machine.html', pipelines: 'gh-machine.html',
                    datasets: 'gh-machine.html', toolkit: 'gh-machine.html' },
  // phone card only: the next event, as on the Events page
  NEXT: { events: ['Next: Thu 14 Jan · 17:00', 'Scraping job ads without getting blocked'] },
};
