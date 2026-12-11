/* Indie Music India · Roadmap workbook content.
   Faithful digital version of the "Artist Workbook".
   Self-serve adaptations from the cohort original: action-item wrapper renamed
   "Your action items" (dropped "before the next session"), "Session notes" ->
   "Your notes", and a few cohort-only lines reframed for a solo artist.
   Edit freely · the engine in index.html renders whatever is here. */
window.WORKBOOK = {
  pillars: [
    "Identity & brand clarity",
    "Production consistency and quality",
    "Distribution and discoverability",
    "Rights and publishing literacy",
    "Revenue diversity",
    "Social media presence",
    "Live performance and networking",
    "Team and infrastructure"
  ],

  sections: [
    /* 0 · START HERE ------------------------------------------------------ */
    {
      id: "start", name: "Start here", tag: "How this works, and your honest starting point.",
      plain: "Two things before you dive in: understand how to use this, and rate where you are today. Be honest here, it makes everything after it work.",
      lesson:{ idea:"You can't fix what you won't measure. Start by telling the truth about where you are.", points:["This isn't a test. A low score just shows you where the biggest wins are hiding.","The artists who grow fastest are honest on day one, not the ones who look good on paper.","You'll re-rate these at the end. Watching the numbers move is the reward."] },
      blocks: [
        { type:"info", title:"How to use this workbook", body:[
          "Work through one section at a time. You don't have to finish it in one sitting, everything saves as you go.",
          "Fill things in as you decide them, not 'later'. A rough answer you can improve beats a blank you never return to.",
          "The action items in each section are the minimum you commit to before moving on.",
          "Come back and change earlier answers as you grow. Your identity, your plan, your numbers, all of it will shift. That's the point."
        ]},
        { type:"fill", id:"you", title:"First, what do we call you?", items:[{id:"name", label:"Your name or artist name", ph:"e.g. Rohit"}] },
        { type:"chips", id:"artist_lang", single:true, title:"What language do you mostly make music in?", help:"This tunes the videos, artists and news we show you across the workbook.", options:[{v:"Punjabi",label:"Punjabi"},{v:"Hindi",label:"Hindi"},{v:"English",label:"English"},{v:"Tamil",label:"Tamil"},{v:"Telugu",label:"Telugu"},{v:"Malayalam",label:"Malayalam"},{v:"Kannada",label:"Kannada"},{v:"Bengali",label:"Bengali"},{v:"Marathi",label:"Marathi"},{v:"Instrumental",label:"Instrumental / no words"},{v:"Other",label:"Other"}] },
        { type:"chips", id:"artist_city", single:true, title:"Which city are you closest to?", help:"So we can point you to the right venues, shows and local scene.", options:[{v:"mumbai",label:"Mumbai"},{v:"delhi",label:"Delhi"},{v:"bengaluru",label:"Bengaluru"},{v:"hyderabad",label:"Hyderabad"},{v:"chennai",label:"Chennai"},{v:"kochi",label:"Kochi"},{v:"pune",label:"Pune"},{v:"goa",label:"Goa"},{v:"other",label:"Somewhere else"}] },
        { type:"chips", id:"act_type", single:true, title:"Are you solo, a band, or a collective?", help:"This changes the advice on splits, decisions and money.", options:[{v:"solo",label:"Solo artist"},{v:"band",label:"A band"},{v:"collective",label:"A collective or crew"}] },
        { type:"chips", id:"craft", single:true, title:"What do you mostly do?", help:"DJs and songwriters build careers differently. This switches on the right advice for you.", options:[{v:"songs",label:"I write, sing or play songs"},{v:"producer",label:"I produce tracks or beats"},{v:"dj",label:"I DJ (I play sets)"},{v:"djprod",label:"I DJ and make my own tracks"}] },
        { type:"chips", id:"release_stage", single:true, title:"Where are you with releasing music?", help:"So we start you in the right place.", options:[{v:"nothing",label:"Nothing out yet"},{v:"few",label:"A few songs out"},{v:"lots",label:"Lots out, leveling up"},{v:"burnt",label:"Spent money before, it didn't work"}] },
        { type:"chips", id:"budget", single:true, title:"What's your budget for promotion?", help:"Be honest, it changes the whole plan.", options:[{v:"none",label:"No budget for promotion"},{v:"small",label:"A small budget"},{v:"real",label:"A real promo budget"}] },
        { type:"chips", id:"dj_gear", single:true, showIf:{f:"craft",is:["dj","djprod"]}, title:"What do you practise your DJ sets on?", options:[{v:"none",label:"No DJ gear yet"},{v:"controller",label:"A controller at home"},{v:"club",label:"I can practise on club gear (CDJs or XDJ)"}] },
        { type:"chips", id:"dj_booked", single:true, showIf:{f:"craft",is:["dj","djprod"]}, title:"Do you already get paid DJ bookings?", help:"So we skip the beginner steps if you are already playing out.", options:[{v:"no",label:"Not yet"},{v:"sometimes",label:"Sometimes"},{v:"regular",label:"Yes, regularly"}] },
        { type:"chips", id:"gear", hideFor:["dj"], single:true, title:"What's your recording setup?", options:[{v:"phone",label:"Just my phone"},{v:"home",label:"Some gear at home"},{v:"studio",label:"A full home studio"},{v:"producer",label:"A producer or studio with connections"}] },
        { type:"pillars", id:"baseline", title:"Your baseline self-assessment",
          help:"Rate yourself 1 to 10 on each pillar, then note your biggest strength and biggest gap. This is your 'before' picture. You'll compare against it at the end.",
          gloss:"Quick translations: Distribution = getting your songs onto Spotify and Apple. Rights = registering so you actually get paid. Revenue diversity = more than one way money comes in. Infrastructure = the people and tools around you. New to all this? Rate low and move on, that's the point." },
        { type:"fill", id:"baseline_top", title:"Sum it up", items:[
          {id:"strengths3", label:"My top 3 strengths right now", ph:"e.g. melodies, consistency, my live energy", long:true},
          {id:"gaps3", label:"My top 3 gaps right now", ph:"e.g. distribution, no press, no email list", long:true},
          {id:"goal1", label:"My single most important goal for this programme", ph:"One clear goal", long:true}
        ]},
        { type:"checklist", id:"start_actions", title:"Your action items", items:[
          {id:"a_baseline", text:"Complete the baseline self-assessment above"},
          {id:"a_bio", text:"Write a 2-sentence artist bio you can share anywhere"},
          {id:"a_goals", text:"Set 3 goals for the next 12 weeks and write them down"},
          {id:"a_intro", text:"Share your bio in one community or group you're part of"},
          {id:"a_handles", text:"Grab the same @handle everywhere you can (Instagram, YouTube), before someone else takes your name"}, {id:"a_handles2", hideFor:["dj"], text:"Claim your Spotify and JioSaavn artist profiles (only possible once your first release is live)"}, {id:"a_mixcloud", showIf:{f:"craft",is:["dj","djprod"]}, text:"Make a Mixcloud profile with the same @handle, it is where your DJ mixes will live"}
        ]},
        { type:"note", id:"start_notes" }
      ]
    },

    /* 1 · CONTEXT & DIAGNOSTIC -------------------------------------------- */
    {
      id: "context", name: "Big picture & your archetype", tag: "Where you sit, and what kind of artist you actually are.",
      plain: "Before tactics, get honest about what winning means for you. Answer these 8 questions, then find your archetype (just the kind of artist you are). It changes what you should double down on.",
      lesson:{ idea:"'Making it' means different things for different artists. Copying the wrong role model is the most common way to waste years.", points:["There are broadly four kinds of artist: Commercial (reach and releases), Non-Commercial (sync, teaching, catalogue), Creator-Artist (audience and content), and Mixed.","Your archetype decides what you double down on. A Creator-Artist chasing playlists, or a Commercial artist ignoring live, both stall.","Study 2 Indian artists 2 years ahead of you in YOUR lane, not the biggest names in a different one."] },
      deepen:{ compare:true, watch:true, news:true },
      blocks: [
        { type:"qa", id:"diagnostic", title:"The 8-question diagnostic", help:"No wrong answers. Write what's true, not what sounds good.",
          gloss:"If a word is new: 'sync' means your music used in a film, ad or show. 'Brand' means paid work with a company. Just answer in your own words.", items:[
          {id:"d1", q:"When you imagine your career in 3 years, what does a good week look like?"},
          {id:"d2", q:"Would you still make music if no one listened?"},
          {id:"d3", q:"What do people most ask you for? (Performances / lessons / content / other)"},
          {id:"d4", q:"What have you actually been paid for in the last 12 months?", ph:"e.g. one wedding gig, or nothing yet, both are fine"},
          {id:"d5", q:"Where do you spend creative time that does not feel like work?"},
          {id:"d6", q:"Do you care how many strangers know your name? (Deeply / Somewhat / Not really)"},
          {id:"d7", q:"Is your instinct to release music or to use it (sync, brand, education)?"},
          {id:"d8", q:"What would you stop doing tomorrow if money was not a factor?"}
        ]},
        { type:"chips", id:"archetype", title:"Based on the diagnostic, my primary archetype is:", single:true,
          options:[
            {v:"commercial", label:"Commercial Artist", desc:"You want reach, releases, a live career, streams."},
            {v:"noncommercial", label:"Non-Commercial Artist", desc:"You want your work used: sync, catalogue, teaching, grants."},
            {v:"creator", label:"Creator-Artist", desc:"Your audience and content are the engine."},
            {v:"mixed", label:"Mixed", desc:"A blend, and that's fine."}
          ]},
        { type:"chips", id:"sync_interest", title:"Even if that's not your main thing: are you also open to sync or licensing work? (your music in a film, ad or show)", single:true,
          options:[{v:"yes",label:"Yes, interested"},{v:"no",label:"Not really"}]},
        { type:"info", title:"What to double down on, by archetype", body:[
          "Commercial Artist: Live circuit every month, 3 to 4 Reels a week, 6 to 8 singles a year, playlist pitching.",
          "Non-Commercial Artist: IPRS/PPL registration (the bodies that pay your royalties), sync catalogue, teaching roster, grant applications.",
          "Creator-Artist: content consistency, getting found in search on YouTube and Spotify, a brand media kit, and real comments and replies.",
          "In plain words: playlist pitching = asking curators to add your song. Sync catalogue = songs ready for films and ads to license. Media kit = a one-page pack about you. Don't stress about all of these now, just note the two that fit you."
        ]},
        { type:"fill", id:"context_change", title:"", items:[
          {id:"change12", label:"The one thing I most want to change about my career in 12 weeks", ph:"One sentence", long:true}
        ]},
        { type:"checklist", id:"context_actions", title:"Your action items", items:[
          {id:"c_diag", text:"Complete the 8-question diagnostic above"},
          {id:"c_arch", text:"Identify your archetype and write what you'll double down on"},
          {id:"c_study", text:"Find 2 Indian indie artists 2 years ahead of you, study how they got there"},
          {id:"c_platforms", text:"List every platform where your music currently lives"}
        ]},
        { type:"note", id:"context_notes" }
      ]
    },

    /* 2 · IDENTITY -------------------------------------------------------- */
    {
      id: "identity", name: "Identity",
      plainDJ: "What people already come to you for, turned into one clear line you can use everywhere.",
      lessonDJ:{ idea:"Promoters book a DJ they can describe in one line. Your taste, your energy and the way you talk to people are your identity.", points:["Start from what people already respond to: read your comments and the messages you get after a set.","Your mix titles, captions and the way you introduce a set should sound like the same person.","Name the rooms and the crowd you play best for. That is who you are for.","One line, used everywhere: your bio, your press kit, your Instagram."] }, tag: "What you stand for, who you're for, how it shows up everywhere.",
      plain: "This is the most important section. If you can say who you are in one sentence, every other decision gets easier.",
      lesson:{ idea:"If you can't say who you are in one sentence, no platform, curator or fan can either.", points:["Your identity sentence is simple: I make ___ for ___. Specific beats broad. Music for everyone reaches no one.","Your strongest songs come from your territory: the places, people and years you keep returning to. Mine that, don't borrow someone else's.","The test: 3 songs back to back, 9 posts in a grid. Do they feel like one artist? Consistency is what makes you recognisable.","Know your rung on the credibility ladder. You climb it one clear step at a time, not in one jump."], example:{ k:"Real case: Reble", lead:"Reble (Daiaphi Lamare) built her identity from her own territory. Growing up in Meghalaya, she took the name Reble in 2019 to mark her own separation from expectations, and released her debut singles independently before any label was involved.", rows:[["Debut single \"Bad\"","2019, independent"],["Identity","Named for rebellion, rooted in Meghalaya"],["First label deal","2022, after 3 years self-released"],["Recognition","Rolling Stone India \"Future of Music\", 2025"]], take:"Her sound and story were specific and hers long before a label got involved. A clear identity is what a label, curator or fan recognises first, build that before you chase anyone else's attention.", src:"Publicly reported (Wikipedia and press)." } },
      deepen:{ compare:true },
      blocks: [
        { type:"fill", id:"dj_identity", showIf:{f:"craft",is:["dj","djprod"]}, title:"Your identity as a DJ", help:"Start from what people already respond to, then make it one line.", items:[
          {id:"di_come", label:"What people come to your mixes or sets for, in their own words (read your comments and messages)", long:true},
          {id:"di_voice", label:"How you talk to people (your mix titles, captions, how you introduce a set) in 3 words"},
          {id:"di_line", label:"One line that covers everything you do, e.g. 'Delhi DJ making ___ for ___' (add 'and songwriter' if you write)", long:true}
        ]},
        { type:"fill", id:"identity_sentence", title:"Write your identity sentence", help:"Fill in the blanks. Don't overthink the first pass.", items:[
          {id:"is_sound", label:"Your sound: I make ___ for ___.", ph:"e.g. moody Punjabi R&B for late-night drives"},
          {id:"is_ref", label:"Your sonic reference: My sound is ___ meets ___.", ph:"e.g. AP Dhillon meets Frank Ocean"},
          {id:"is_listener", label:"Your listener: My listener is ___ who feels ___.", ph:"e.g. a 19-year-old far from home who feels homesick"}
        ]},
        { type:"qa", id:"territory", hideFor:["dj"], title:"Your storytelling territory", help:"Where your realest songs come from. Take your time.", items:[
          {id:"t1", q:"What have you thought about most in the last 5 years that you've never fully explained to another person?", ph:"e.g. leaving my town, a friendship that ended, faith, money at home"},
          {id:"t2", q:"What specific place, relationship, or period do you return to in unguarded moments?"},
          {id:"t3", q:"What do you understand about your language, city, community or generation that you don't hear other artists describing accurately?"}
        ]},
        { type:"fill", id:"identity_map", title:"Your identity map", help:"Pull the above together.", items:[
          {id:"im_sonic", label:"My sonic identity in one sentence", long:true},
          {id:"im_territory", label:"My storytelling territory (what I return to)", long:true},
          {id:"im_listener", label:"My specific listener (one person, one situation)", long:true},
          {id:"im_final", label:"The identity sentence, final version (under 15 words): I make ___ for ___.", ph:"Your finished sentence"}
        ]},
        { type:"table", id:"ladder", title:"Where are you on the credibility ladder?",
          help:"Tick the rung you're on now, then set your target for 12 weeks below.",
          gloss:"Quick words: support / opening act = you play before the main artist. Headline = the show is under your name. Cap = how many people the venue holds. Monthly listeners = the number on your Spotify profile. Not sure? Pick the lowest rung that sounds like you.",
          columns:[
            {key:"rung", label:"Rung", type:"readonly"},
            {key:"desc", label:"What it looks like", type:"readonly"},
            {key:"here", label:"Here now?", type:"check"}
          ],
          rows:[
            {id:"r5", cells:{rung:"5 · Multi-city touring artist", desc:"3–5 city tour, 200–500 cap venues, festival billing, brand deals"}},
            {id:"r4", cells:{rung:"4 · Own headline show (50–150 cap)", desc:"Consistent releases, 10K+ monthly listeners, one press profile"}},
            {id:"r3", cells:{rung:"3 · Opening act / support slot", desc:"3+ releases, IPRS/PPL registered, 1K+ monthly listeners"}},
            {id:"r2", cells:{rung:"2 · Open mic / community shows", desc:"1–2 releases distributed, social presence, identity sentence written"}},
            {id:"r1", cells:{rung:"1 · Pre-release / production phase", desc:"No releases yet, identity forming, building skills"}}
          ]},
        { type:"chips", id:"ladder_now", title:"I am currently on rung:", single:true,
          options:[{v:"1",label:"1"},{v:"2",label:"2"},{v:"3",label:"3"},{v:"4",label:"4"},{v:"5",label:"5"}]},
        { type:"chips", id:"ladder_target", title:"My target rung in 12 weeks:", single:true,
          options:[{v:"1",label:"1"},{v:"2",label:"2"},{v:"3",label:"3"},{v:"4",label:"4"},{v:"5",label:"5"}]},
        { type:"table", id:"catalogue_triage", showIf:[{f:"release_stage",is:["few","lots","burnt"]}], title:"Your catalogue: pick your lane",
          help:"Songs in five different genres read as five different artists. List what you've released, then decide what you'll keep building on. You don't delete anything, you just stop pushing what doesn't fit.",
          columns:[
            {key:"track", label:"Release", type:"text"},
            {key:"genre", label:"Genre / mood", type:"text"},
            {key:"crowd", label:"How people react (sets, comments, saves)", type:"chips", options:["Strong","Some","Not yet"]},
            {key:"fit", label:"Fits the artist I want to be?", type:"chips", options:["Yes","Partly","No"]},
            {key:"do", label:"Decision", type:"chips", options:["Build on this","Leave up, stop pushing","Side project / alias"]}
          ],
          rows:[{id:"ct1",cells:{}},{id:"ct2",cells:{}},{id:"ct3",cells:{}},{id:"ct4",cells:{}},{id:"ct5",cells:{}},{id:"ct6",cells:{}}]},
        { type:"info", id:"lane_rule", showIf:[{f:"release_stage",is:["few","lots","burnt"]}], title:"How to choose your lane", body:[
          "Pick 1 lane, 2 at most, for the next 12 months. The winner is usually the track where reaction (crowd, saves, messages) and your own excitement overlap, not the one with the most streams from a lucky playlist.",
          "Everything new you release should sit in that lane, so a stranger who likes one song likes the next. Range can come later, once people know what you stand for.",
          {text:"For a DJ who also writes: your club sound and your songs can be one artist if they share something you can name (the language, a mood, a vocal, a tempo range). If they share nothing, release the off-lane music under a separate name and keep your main name for the lane people already book you for.", showIf:{f:"craft",is:["djprod"]}}
        ]},
        { type:"checklist", id:"brand_kit", title:"Your brand kit", gloss:"Do these once, then reuse them everywhere for a year.", items:[
          {id:"bk_name", text:"Name check: search your artist name on Google, Spotify, Apple Music, YouTube and Instagram. If another artist already owns it, add something distinctive now, before you grow."},
          {id:"bk_handles", text:"Grab the same handle on Instagram, YouTube, TikTok/Moj, SoundCloud and Mixcloud, even the ones you won't use yet"},
          {id:"bk_tm", hideFor:["dj"], text:"Once you're earning from the name, ask a lawyer about registering it as a trademark (class 41 covers entertainment; it's an online filing in India)"},
          {id:"bk_vis", text:"Write a one-line visual brief: 3 colours, 1 typeface, and 3 words for how your photos should feel (e.g. 'neon, close, unposed')"},
          {id:"bk_photo", text:"Get 5 press photos that match that brief: 2 landscape, 2 portrait, 1 square, in good light, at least one without your gear"},
          {id:"bk_logo", text:"Use your name in your one typeface as your logo. A designed logo can wait until it's on merch or posters"}
        ]},
        { type:"builder", id:"bio_builder", title:"Write your bio and one-liners", file:"artist-bio",
          help:"Answer a few taps and you get a short bio, a long bio and a promoter one-liner, ready to paste into Spotify, Instagram, your EPK and pitch emails.",
          fields:[
            {id:"name", kind:"text", label:"Your artist name", ph:"Artist name"},
            {id:"city", kind:"text", label:"Where you're based", ph:"e.g. New Delhi"},
            {id:"what", kind:"chips", label:"What you do", options:["DJ and producer","singer-songwriter and DJ","singer-songwriter","producer","band"]},
            {id:"sound", kind:"text", label:"Your sound in a few words (from your identity sentence)", ph:"e.g. Hindi vocals over warm, late-night house"},
            {id:"for", kind:"text", label:"Who it's for, or when it hits", ph:"e.g. the last hour of the night"},
            {id:"proof", kind:"text", label:"Your strongest proof (a residency, a big gig, a playlist, a number)", ph:"e.g. plays regularly across Delhi's club nights"},
            {id:"latest", kind:"text", label:"Your latest or next release", ph:"Track title"},
            {id:"next", kind:"text", label:"What you're building toward next", ph:"e.g. a hybrid live set of her own songs"}
          ],
          template:[
            "SHORT BIO (Spotify, Instagram, under 50 words)",
            "{name} is a {city}-based {what} making {sound} for {for}. {proof}. Latest: {latest}.",
            "",
            "LONG BIO (EPK, press, about 100 words)",
            "{name} is a {what} from {city}. The sound is {sound}, music for {for}. {proof}.",
            {when:{f:"what", is:["DJ and producer","singer-songwriter and DJ","producer"]}, text:"That time behind the decks shapes every record: tracks built to work on a dancefloor and to stay with you after it."},
            "The latest release is {latest}. Next, {name} is working on {next}.",
            "",
            "ONE-LINER (pitch emails, promoter DMs)",
            "{name}: {city} {what}, {sound}. {proof}."
          ] },
        { type:"checklist", id:"identity_actions", title:"Your action items", items:[
          {id:"i_blind", hideFor:["dj"], text:"Play 3 of your tracks back-to-back with no name visible. Ask a friend: are these the same artist?"},
          {id:"i_grid", text:"Screenshot your last 9 Instagram posts. Do they look like one artist? If not, that's your visual brief."},
          {id:"i_test", text:"Write your identity sentence and test it on someone outside music"},
          {id:"i_infl", text:"List your 3 biggest influences. For each: what sonic detail do you love? What's missing in all three?"},
          {id:"i_aud", text:"Define your audience in one sentence, a specific person in a specific situation, not 'music lovers in India'"}
        ]},
        { type:"note", id:"identity_notes" }
      ]
    },

    /* 3 · PRODUCTION ------------------------------------------------------ */
    {
      id: "production", name: "Production",
      plainDJ: "Your set is your release. This is about your library, your sound and a mix good enough to send a promoter.",
      lessonDJ:{ idea:"For a DJ, the set is the product. Promoters book a sound they can describe and a DJ they can trust with a room.", points:["Own and organise your library: bought, tagged with BPM, key and energy, and pruned often.","Record every practice. Your best recorded mix is your demo, your pitch and your proof.","Learn the club standard (CDJs or XDJs played off a USB) so any booth feels familiar.","Read the room before you play to it. The warm-up is a skill, not a lesser slot."] }, tag: "A release workflow that matches your ambition.",
      plainDP: "Your songs and your club tracks follow different rules. This is about finishing both, and making versions DJs (including you) can actually play.",
      lessonDP:{ idea:"A DJ-producer's tracks have two jobs: work in a set, and work for a listener at home. Make versions for both.", points:["Vocal songs for streaming still need a fast hook. Club tracks need a mixable intro and outro instead.","Release every original as a radio edit and an extended (club) mix, each with its own ISRC, so DJs can play it.","Test unreleased tracks in your own sets first. The floor is your focus group."], example:{ k:"Real example", lead:"Nucleya rebuilt himself from a band member into a solo producer by putting Indian street and film sounds into club-ready tracks, testing them in his own sets, and only then releasing them. The tracks that worked live became the releases." } },
      plain: "Great songs stuck on your phone don't count. This is about finishing, and making the first 30 seconds impossible to skip.",
      lesson:{ idea:"On streaming, the first 30 seconds decide everything. A great song no one finishes doesn't count.", points:["Hook before 0:45, keep it under 3:30. Play every track from 0:00 and ask: would I skip this at 0:30 on a playlist?","The first 5 seconds should be unmistakably you. Name the exact moment that is your hook.","Finished and out beats perfect and stuck. Set a release cadence, say one song every 6 weeks, and protect it.","Know the full cost of a track (production, mix, master, art, distribution) so you can tell what's worth it."], example:{ k:"Real case: Anuv Jain", lead:"Anuv Jain built one of India's most-streamed independent catalogues from a home setup, with no label. He wrote and uploaded a demo of 'Baarishein' at 17 in 2012, re-recorded and released it in 2018, and kept going straight to listeners on Spotify, YouTube and Instagram, usually just his voice and a guitar or ukulele.", rows:[["First demo","2012, age 17, at home"],["Official release of 'Baarishein'","2018"],["Label","None, direct to platforms"],["Usual setup","Voice + guitar or ukulele"]], take:"He did not wait for a studio or a deal. Record what you can, where you are, release it, and keep the habit. Budget and polish come later. A real song and a steady cadence come first.", alt:"Record on your phone in a quiet room, mix free on BandLab (any device), GarageBand (free on Mac or iPhone) or Cakewalk Sonar's free tier (Windows), and master free with BandLab. Your first single can cost nothing but time. Spend money only once a song proves people finish it.", altSmall:"Put your few thousand rupees into ONE good mix, not gear. A clean mix on a phone recording beats a muddy mix on expensive gear. Master free with BandLab and save the rest for the next song.", src:"Publicly reported (Wikipedia and press interviews)." } },
      deepen:{ watch:true, read:[{label:"New-release checklist",href:"/toolkit/new-release-checklist/"}] },
      blocks: [
        { type:"table", id:"anatomy", hideFor:["dj"], title:"Anatomy of your next song",
          help:"Streaming rewards songs that hook fast. Fill in your track's timestamps against the targets. (This is for vocal songs. Club tracks follow different rules, covered further on.)",
          columns:[
            {key:"sec", label:"Section", type:"readonly"},
            {key:"target", label:"Target", type:"readonly"},
            {key:"yours", label:"Your track", type:"text"}
          ],
          rows:[
            {id:"intro", cells:{sec:"Intro", target:"Under 15 seconds"}},
            {id:"hook", cells:{sec:"First hook arrival", target:"Before 45 seconds"}},
            {id:"v1", cells:{sec:"Verse 1", target:"30–45 seconds"}},
            {id:"chorus", cells:{sec:"Chorus", target:"20–30 seconds"}},
            {id:"dur", cells:{sec:"Total duration", target:"Under 3:30"}}
          ]},
        { type:"qa", id:"sonic_test", hideFor:["dj"], title:"Sonic identity test", items:[
          {id:"st1", q:"What makes the first 5 seconds unmistakably you?"},
          {id:"st2", q:"What specific moment is the hook? (e.g. 'the line at 0:38')"},
          {id:"st3", q:"What will a listener feel at 1 minute? (name the emotion precisely)"}
        ]},
        { type:"table", id:"pipeline", hideFor:["dj"], title:"Your release pipeline",
          help:"Every track you have in flight. Where is it stuck?",
          columns:[
            {key:"name", label:"Track", type:"text"},
            {key:"stage", label:"Stage", type:"chips", options:["idea","demo","mixed","mastered","ready"]},
            {key:"block", label:"Blocking issue", type:"text"},
            {key:"window", label:"Release window", type:"text"}
          ], rows:6 },
        { type:"fill", id:"pipeline_q", hideFor:["dj"], title:"", items:[
          {id:"p_ready6", label:"How many releases do I have ready in the next 6 months?"},
          {id:"p_block", label:"What is blocking the tracks in early stages?", long:true}
        ]},
        { type:"info", id:"rec_phone", hideFor:["dj"], showIf:{f:"gear",is:["phone"]}, title:"Recording on just your phone is completely fine", body:[
          "Plenty of tracks that chart were cut on a phone. Your room matters more than your gear.",
          "Record in the smallest soft space you have, a cupboard or under a blanket, to kill the echo.",
          "Hold the phone a hand-span away and slightly off to the side so hard consonants do not pop. Do a few takes.",
          "A ₹500 to ₹1,500 clip-on mic plus a free app like BandLab gets you most of the way. Spend on a mix and master before you spend on gear."
        ]},
        { type:"info", id:"rec_home", hideFor:["dj"], showIf:{f:"gear",is:["home"]}, title:"A little home gear: the mix is where it usually breaks", body:[
          "A cheap mic and a laptop are enough to make a release-ready song. The weak link is almost never the mic, it is the room and the mix.",
          "Fix the room first, for free: record in a small soft space, hang a blanket or duvet behind you, and keep the mic away from hard, bare walls.",
          "Get one song mixed properly, by a freelancer or by learning it yourself, before you buy any more gear. A good mix on cheap gear beats a bad mix on expensive gear.",
          "Master free on BandLab to finish, and hold your cadence: one solid single every 4 to 6 weeks."
        ]},
        { type:"info", id:"rec_studio", hideFor:["dj"], showIf:{f:"gear",is:["studio","producer"]}, title:"You have the gear. Now the bottleneck is shipping", body:[
          "Your setup is not what is holding you back. Consistency is.",
          "Pick a release rhythm you can actually sustain: a single every 4 to 6 weeks beats a perfect album once a year.",
          "Use the quality you have to nail the first 15 seconds and a clean, competitive master, then move straight to the next one."
        ]},
        { type:"info", id:"dj_craft", showIf:{f:"craft",is:["dj","djprod"]}, title:"For a DJ, the set is your release", body:[
          "What a promoter books is a clear sound, clean mixing and the ability to read a room. Not your gear.",
          "Learn free first: Mixxx is free, open-source DJ software that runs on any laptop, and Rekordbox and Serato both have free versions to learn on, though some features need supported hardware or a paid plan. Practise on what you have before you buy anything.",
          "Learn the club standard early: most clubs in India run Pioneer DJ CDJ or XDJ players. Prepare your tracks in Rekordbox and play off a USB stick, so you can walk into any booth and play.",
          "Own your library: buy your tracks on Beatport, Bandcamp or Traxsource, or get them straight from artists. Files from streaming apps are not yours to play out. Tag every track with BPM, key and an energy rating so you can build sets fast.",
          "Record every practice session. Your first 60-minute mix that you would happily send to a promoter is the most important thing you make this quarter."
        ]},
        { type:"table", id:"dj_set", showIf:{f:"craft",is:["dj","djprod"]}, title:"Your signature set",
          help:"Promoters book a sound they can describe in one line. Pin yours down.",
          columns:[
            {key:"el", label:"Element", type:"readonly"},
            {key:"yours", label:"Yours", type:"text"}
          ],
          rows:[
            {id:"ds_sound", cells:{el:"My sound in one line (genres + BPM range)"}},
            {id:"ds_3", cells:{el:"3 tracks that define my sets"}},
            {id:"ds_open", cells:{el:"How I open a set (the warm-up)"}},
            {id:"ds_peak", cells:{el:"My peak-time move"}},
            {id:"ds_close", cells:{el:"How I close"}},
            {id:"ds_len", cells:{el:"Longest set I can play well today (1 hour, 2 hours, more)"}}
          ]},
        { type:"qa", id:"dj_room", showIf:{f:"craft",is:["dj","djprod"]}, title:"Reading the room", items:[
          {id:"dr1", q:"The floor is empty at 10pm and you are the opener. What do you play, and why?"},
          {id:"dr2", q:"Describe a moment you lost a crowd. What would you do differently now?"},
          {id:"dr3", q:"Which 2 DJs in your sound do you study, and what exactly do they do that you don't yet?"}
        ]},
        { type:"info", id:"dj_prod", showIf:{f:"craft",is:["djprod"]}, title:"Your own tracks: what turns a DJ into a name", body:[
          "Lots of DJs play the same tracks. Your own edits and productions are what make promoters remember you and other DJs play you.",
          "Start with edits of tracks you already play, then originals. Test every one in your sets before you release it. If the floor reacts, that is your next release.",
          "Club tracks follow different rules from radio songs: give DJs a mixable intro and outro (16 to 32 bars of beat) and a clear groove or drop. The 'hook before 0:45' rule for songs does not apply here.",
          "Unofficial edits and bootlegs of other people's songs are widely played in sets, but legally they are tolerated, not allowed: an edit is a new version of someone else's work, and the venue's licence covers the original recording, not your edit. Never sell, upload or distribute them. An official remix needs a yes from both the label (the recording) and the publisher (the song).",
          "Real case: Nucleya (Udyan Sagar) co-founded the band Bandish Projekt in 1998, left in 2007 and rebuilt himself as a solo act, and it was slow going at first. His first EP, Koocha Monster, came out in 2013, built on Indian street and film sounds, and he launched his debut album Bass Rani in 2015 at a Ganpati visarjan on the streets of Mumbai. A sound nobody else had, made in his own tracks, is what made him (publicly reported, Wikipedia)."
        ]},
        { type:"info", id:"dp_versions", showIf:{f:"craft",is:["djprod"]}, title:"Make your music DJ-ready", body:[
          "For every original: master a radio edit (for streaming and playlists) and an extended mix (16 to 32 bars of beat in and out, for DJs). Give each its own ISRC so plays are tracked separately.",
          "Make an acapella and an instrumental of your vocal tracks. Other DJs will mix your voice into their sets, which carries your name into rooms you're not in.",
          "Play unreleased tracks in your sets as IDs. When people ask 'ID?', you know what to release next. Add your tracklists to 1001Tracklists so your IDs get noticed by other DJs.",
          "Send finished club tracks to DJs before release through a promo pool. LabelRadar (part of Beatport Group, free for artists) and Inflyte (paid) are the common ones, or a simple private SoundCloud link to 20 DJs you know.",
          "Swap remixes with a producer at your level: you remix one of theirs, they remix one of yours. Two audiences, two releases, no money spent."
        ]},
        { type:"checklist", id:"dj_craft_actions", showIf:{f:"craft",is:["dj","djprod"]}, title:"Your DJ action items", items:[
          {id:"dc_soft", showIf:{f:"dj_booked",not:["sometimes","regular"]}, text:"Set up free DJ software (Mixxx, or the free Rekordbox or Serato) and import your library"},
          {id:"dc_nogear", text:"No gear yet? Start on Mixxx with just your laptop. Don't buy a controller until you have practised for a month.", showIf:[{f:"dj_gear",is:["none"]},{f:"dj_booked",not:["sometimes","regular"]}]},
          {id:"dc_tag", showIf:{f:"dj_booked",not:["sometimes","regular"]}, text:"Tag your library: BPM, key and an energy rating on every track"},
          {id:"dc_buy", text:"Buy (don't rip) the 20 tracks you play most"},
          {id:"dc_prac", text:"Practise 3 times a week and record every session"},
          {id:"dc_mix", text:"Record one 60-minute mix you'd send to a promoter, and fill in your signature set above"},
          {id:"dc_club", text:"Get time on club CDJs or XDJs before your first booking: ask a venue for an afternoon slot, or book practice time at a DJ studio", showIf:[{f:"dj_gear",not:["club"]},{f:"dj_booked",not:["sometimes","regular"]}]},
          {id:"dc_prune", showIf:{f:"dj_booked",is:["sometimes","regular"]}, text:"Prune your library: drop tracks you have stopped playing, and tag every new one with BPM, key and energy"},
          {id:"dc_edit", text:"Finish one edit or original and test it in 3 sets before you release it", showIf:{f:"craft",is:["djprod"]}}
        ]},
        { type:"checklist", id:"production_actions", hideFor:["dj"], title:"Your action items", items:[
          {id:"pr_30", text:"Run the 30-second test: play each track from 0:00. Would you skip it at 0:30 on a playlist? Fix the intro first."},
          {id:"pr_map", text:"Map your full release pipeline above"},
          {id:"pr_cadence", text:"Set how often you'll release, for example one song every 6 weeks"},
          {id:"pr_prod", text:"Research 2 producers in your genre you respect, reach out to one"},
          {id:"pr_cost", text:"Calculate the full cost of your last track (production, mix, master, art, distribution). Value for money?"}
        ]},
        { type:"note", id:"production_notes" }
      ]
    },

    /* 4 · DISTRIBUTION ---------------------------------------------------- */
    {
      id: "distribution", name: "Distribution",
      plainDJ: "Getting your mixes heard and yourself booked: where mixes live, what promoters open, and how to keep the audience you build.",
      lessonDJ:{ idea:"A mix can't go to Spotify, but it can still find you an audience, if it lives in the right places.", points:["Full mixes live on Mixcloud, which is built and licensed for them.","Short clips travel on Instagram and YouTube. Full sets of other people's music get muted or claimed there.","Your press kit is one link: mixes, a set video, your sound in one line, your fee.","Every mix should send people somewhere you own: a WhatsApp Channel or an email list."] }, tag: "Everywhere it needs to be, with the right metadata.",
      plain: "Getting on Spotify is the easy part. Doing it with clean metadata, a real launch plan, and a way to keep the listeners you get is what separates you.",
      lesson:{ idea:"Getting on Spotify is easy. Getting found, and keeping the listeners you get, is the real game.", points:["A distributor puts you everywhere; clean metadata (credits, language, tags, ISRC) is what makes you discoverable and paid.","Your EPK is the one pack that opens doors with curators, venues and press. Build it once, keep it sharp.","A release is a sequence, not a day. Work the launch plan from 6 weeks out so pitching windows aren't missed.","Watch your fan funnel: the leak is usually between heard-it-once and came-back. An email list or WhatsApp Channel is how you own the relationship."], example:{ k:"Real case: Ritviz", lead:"Ritviz had no label pushing him. He entered the 2017 Bacardi House Party Sessions, won, and 'Udd Gaye' went out through All India Bakchod's YouTube channel in November 2017. It became one of the biggest party anthems of the year.", rows:[["Released","November 2017, digital-first"],["How it reached people","Won a competition, posted on YouTube"],["Plays on JioSaavn","26 million+"],["Label at the time","Independent"]], take:"One well-placed digital release did what an ad budget could not. Getting found is about the right platform and the right moment, not spend. Pitch your song to the competitions, playlists and channels your genre actually lives on.", alt:"Use a genuinely free distributor like RouteNote (you upload free and keep 85%), a free Canva cover, and a WhatsApp Channel instead of ads. Owning the relationship costs nothing, it just takes asking every single time.", altSmall:"Spend your small budget on one thing: a proper cover or a short teaser edit for the release, not ads. Submit to the same free competitions and curator channels Ritviz used, that reach doesn't cost money.", src:"Publicly reported (Wikipedia and press)." } },
      deepen:{ read:[{label:"Build your EPK (guide)",href:"/guides/electronic-press-kit-epk-india/"},{label:"12-week release plan",href:"/guides/12-week-release-plan-india/"},{label:"Get on Spotify editorial playlists",href:"/guides/spotify-editorial-playlists-india/"},{label:"Playlist target sheet",href:"/toolkit/streaming-playlist-target-sheet-india/"}] },
      blocks: [
        { type:"info", id:"dj_mixes", showIf:{f:"craft",is:["dj","djprod"]}, title:"Where your DJ mixes live (and where they get taken down)", body:[
          "A DJ mix of other people's tracks normally can't go on Spotify, JioSaavn or Apple Music through a regular distributor. It is not your recording to distribute, so expect it to be rejected or taken down.",
          "Mixcloud is built for DJ mixes and says it has licensing deals with the major labels and publishers, so the artists in your mix get paid. Make it the home for your full mixes. Follow its rules: always add the full tracklist, use no more than 4 tracks by one artist (and never more than 3 of them in a row) and no more than 3 from one release, or Mixcloud can restrict who can hear the mix.",
          "SoundCloud and YouTube can take full mixes down or mute them when they detect copyrighted tracks. Use them for clips and for your own productions.",
          "Instagram and live streams mute or block copyrighted audio too. A 20-second clip of the floor reacting travels further than a full set anyway.",
          "Online radio and mix series are how DJs get heard by other DJs and promoters. Look for the mix series run by collectives, labels and online radio stations in your sound (India's best-known, Boxout.fm, stopped regular broadcasts in 2022 and is being rebuilt, so check what any series is taking right now). Active as of December 2026: Wild City's guest mix series (music@thewildcity.com), New Delhi Community Radio, NTS's 'Explorations w/ Digging In India', and KISSA In-Store Radio from Antariksh Records. Pitch a guest mix to the ones that fit."
        ]},
        { type:"info", id:"mix_channel", showIf:{f:"craft",is:["dj","djprod"]}, title:"Already have a mix audience? Point it at your own music", body:[
          "If people already watch or stream your mixes, your problem is not getting heard. It is that they don't know your own music yet. That is a much better problem to have.",
          "What the mixes actually pay: when a mix uses other people's tracks, YouTube's Content ID lets those owners block the video, track it, or run ads on it and keep the money. A mix channel can be big and still pay you almost nothing directly. Its value is the audience, not the ad money.",
          "The real risk: Content ID claims usually don't hurt your channel. Copyright strikes do. They come from a formal takedown request, each one expires after 90 days once you complete YouTube's short Copyright School, and 3 at once can get a channel and every video on it removed. Keep a copy of every mix on Mixcloud, with a full tracklist and within its per-artist limits.",
          "Own the relationship: put a WhatsApp Channel or email sign-up link in the first line of every description and in a pinned comment. If a platform ever drops you, those people stay with you.",
          {text:"Your track in every mix: put one of your own songs in the first 10 minutes of each mix, where people actually get to, and list it in the tracklist with a timestamp. A mix built around your new release is the best launch you have. Ask your distributor to allowlist your channel so your own uploads aren't claimed.", showIf:{f:"craft",is:["djprod"]}},
          {text:"Link it where viewers look: the first line of the description, a pinned comment (for example, 'the track at 06:40 is mine, here it is on Spotify'), and an end screen pointing to your song.", showIf:{f:"craft",is:["djprod"]}},
          {text:"One channel, not two: ask your distributor whether they can request a YouTube Official Artist Channel. If YouTube approves it, it joins your mix channel with the automatic channel YouTube makes for your songs, so your subscribers see your releases in the same place. Plan on at least three official releases delivered to YouTube by your distributor (YouTube's own pages vary, three is the safe bar), and the request goes through them. YouTube wants the channel to be focused on your own music, so while it is mostly mixes of other people's songs it may say no until more of your own music is on it.", showIf:{f:"craft",is:["djprod"]}},
          "Your mixes are already a brand: the titles, the way you write your descriptions and the genres you blend all say who you are. Carry the same voice into your own songs, artwork and captions so it all feels like one artist."
        ]},
        { type:"info", id:"gig_capture", showIf:{f:"craft",is:["dj","djprod"]}, title:"Turn the crowd in front of you into listeners", body:[
          "Your biggest audience isn't online, it's the room you play every weekend. Most of them leave without knowing your name. Fix that at every gig.",
          "Put a small QR code at the booth that goes to one link: your WhatsApp Channel or Instagram, with your Spotify one tap away. Ask the promoter to add it to their story.",
          "Play one of your own tracks in the peak hour and say it once on the mic: 'this one's mine, it's out now'. Film the room.",
          "Ask promoters to bill you as 'DJ set with originals' or 'plays her own tracks'. It tells the crowd you're an artist, not just a DJ.",
          "Within 24 hours, post the clip with the track name on screen and a link sticker. Tag the venue and promoter so it reaches their crowd too."
        ]},
        { type:"table", id:"gig_funnel", showIf:{f:"craft",is:["dj","djprod"]}, title:"Your gig-to-listener tracker",
          help:"One row per gig. After four gigs you'll see which rooms and which of your tracks actually turn into followers.",
          columns:[
            {key:"gig", label:"Gig (night / venue / date)", type:"text"},
            {key:"own", label:"Your tracks played", type:"text"},
            {key:"follows", label:"New followers that week", type:"text"},
            {key:"joins", label:"New WhatsApp/email sign-ups", type:"text"}
          ],
          rows:[{id:"gf1",cells:{}},{id:"gf2",cells:{}},{id:"gf3",cells:{}},{id:"gf4",cells:{}}]},
        { type:"table", id:"mix_funnel", showIf:{f:"craft",is:["djprod"]}, title:"Your mix audience to your own music",
          help:"Fill this in once a month. The point is to watch the bottom rows grow.",
          columns:[
            {key:"metric", label:"Metric", type:"readonly"},
            {key:"num", label:"Your number", type:"text"},
            {key:"aim", label:"What to watch", type:"readonly"}
          ],
          rows:[
            {id:"mf1", cells:{metric:"Subscribers on your mix channel", aim:"Your audience. This is the pool you are drawing from."}},
            {id:"mf2", cells:{metric:"Views on your best mix this month", aim:"Which style of mix pulls people in. Make more of that one."}},
            {id:"mf3", cells:{metric:"Monthly listeners on your own songs", aim:"Should rise every month a mix carries your track. If it doesn't, move your track earlier and link it harder."}},
            {id:"mf4", cells:{metric:"WhatsApp Channel or email subscribers", aim:"The people you can reach even if a platform drops you."}},
            {id:"mf5", cells:{metric:"Mixes this month with your own track in them", aim:"Every one, from now on."}}
          ]},
        { type:"checklist", id:"mix_actions", showIf:{f:"craft",is:["dj","djprod"]}, title:"Mix channel action items", items:[
          {id:"mx_backup", text:"Back up every mix on Mixcloud"},
          {id:"mx_own", text:"Add a WhatsApp Channel or email sign-up link to the first line of every mix description"},
          {id:"mx_strike", text:"Check YouTube Studio for copyright strikes (not just claims), and keep that count at zero"},
          {id:"mx_track", text:"Put your own track in your next mix in the first 10 minutes, with a timestamp and a pinned comment linking to it, and ask your distributor to allowlist your channel", showIf:{f:"craft",is:["djprod"]}},
          {id:"mx_oac", text:"Ask your distributor whether they can request an Official Artist Channel (YouTube can say no while the channel is mostly other people's music)", showIf:{f:"craft",is:["djprod"]}},
          {id:"mx_release", text:"For your next release, build a mix around it and post it in release week", showIf:{f:"craft",is:["djprod"]}},
          {id:"mx_voice", text:"Write your mix-channel voice in one line (how your titles and descriptions sound) and use the same voice in your bio and captions"}
        ]},
        { type:"table", id:"epk", hideFor:["dj"], tools:[{kind:"template",label:"EPK / one-sheet template",href:"/toolkit/one-sheet-example/"},{kind:"template",label:"Label copy template",href:"/toolkit/label-copy-template/"}], title:"Your EPK (electronic press kit) checklist",
          help:"The pack you send to curators, press and venues. Mark each element.",
          gloss:"An EPK is just a one-page pack about you: a short bio, your best songs, 2 photos, a live video, and how to reach you. That's it. Only have rough tracks, mp3s and no logo yet? Totally normal, build these pieces one at a time.",
          columns:[
            {key:"el", label:"Element", type:"readonly"},
            {key:"status", label:"Status", type:"chips", options:["Done","In progress","Missing"]},
            {key:"link", label:"Link / notes", type:"text"}
          ],
          rows:[
            {id:"e1", cells:{el:"150-word bio, third person, identity sentence as the opening line"}},
            {id:"e2", cells:{el:"Best 3 tracks, embeddable streaming links"}},
            {id:"e3", cells:{el:"2 press photos (hi-res 300dpi+, consistent visual identity)"}},
            {id:"e4", cells:{el:"1–3 press quotes or reviews (or a notable curator quote)"}},
            {id:"e5", cells:{el:"Live performance video (even a phone video of a real show)"}},
            {id:"e6", cells:{el:"Contact + booking details with fee range"}}
          ]},
        { type:"fill", id:"epk_q", hideFor:["dj"], title:"", items:[
          {id:"epk_block", label:"Would you send this EPK to Wild City right now without editing? If no, what's the one thing blocking you?", long:true}
        ]},
        { type:"fill", id:"plan_release", hideFor:["dj"], tools:[{kind:"template",label:"Release plan example",href:"/toolkit/release-plan-example/"}], title:"Plan your next release", gloss:"A few words you'll see a lot: DSP = a streaming app (Spotify, Apple, JioSaavn, Amazon). Pre-save = a link fans tap before release day so the song auto-saves when it drops. Editorial = a real person at a streaming app choosing to playlist you. UGC = posts fans make that you can re-share.", items:[
          {id:"nr_title", label:"Track title"},
          {id:"nr_writers", label:"Composer / lyricist"},
          {id:"nr_date", label:"Target release date"},
          {id:"nr_distro", label:"Distributor"},
          {id:"nr_hook", label:"15–30 second hook moment (timestamp)"}
        ]},
        { type:"checklist", id:"prerelease", hideFor:["dj"], tools:[{kind:"template",label:"New release checklist",href:"/toolkit/new-release-checklist/"},{kind:"template",label:"Song metadata sheet",href:"/toolkit/song-master-metadata-sheet/"},{kind:"template",label:"Playlist target sheet",href:"/toolkit/streaming-playlist-target-sheet-india/"}], title:"Pre-release checklist",
          gloss:"Quick words: ISRC is a free ID code your distributor gives each song. Metadata is the song's info: title, credits, language, genre. Content ID is what claims your song on YouTube so you get paid for it.", items:[
          {id:"x1", text:"Instrumental version ready"},
          {id:"x2", text:"ISRC code confirmed"},
          {id:"x3", text:"Composer / lyricist credits in distributor"},
          {id:"x4", text:"Language tag set correctly"},
          {id:"x5", text:"Mood and genre tags added"},
          {id:"x6", text:"Spotify editorial pitch submitted (at least 7 days before release)"},
          {id:"x7", text:"3 Reels / Shorts / Moj assets created from the 15–30 second hook"},
          {id:"x8", text:"YouTube video scheduled for release day"},
          {id:"x9", text:"Email list announcement drafted"},
          {id:"x10", text:"IPRS registration includes this composition"},
          {id:"x11", text:"Content ID confirmed active via distributor"}
        ]},
        { type:"table", id:"launch", hideFor:["dj"], tools:[{kind:"template",label:"Social media calendar",href:"/toolkit/social-media-calendar/"}], title:"Your launch sequence",
          help:"The countdown. Tick each as you complete it.",
          columns:[
            {key:"when", label:"Timeline", type:"readonly"},
            {key:"do", label:"Action", type:"readonly"},
            {key:"done", label:"Done?", type:"check"}
          ],
          rows:[
            {id:"l6w", cells:{when:"6 weeks before", do:"Metadata complete. Distributor upload submitted. Instrumental uploaded."}},
            {id:"l4w", cells:{when:"4 weeks before", do:"3–5 Reels/Shorts created. Press note written. Email draft ready."}},
            {id:"l2w", cells:{when:"2 weeks before", do:"Press note sent to Rolling Stone India, Wild City, Indian Music Diaries. Pre-save link posted."}},
            {id:"l7d", cells:{when:"7 days before", do:"Spotify editorial pitch submitted. JioSaavn ArtistOne done. Amazon Music for Artists pitch submitted. YouTube scheduled."}},
            {id:"l3d", cells:{when:"3 days before", do:"Pre-save Reel posted. Stories countdown begins. Email to list sent."}},
            {id:"lday", cells:{when:"Release day", do:"YouTube live. Release Reel posted. Stories with Spotify link. Reply to every comment."}},
            {id:"l25", cells:{when:"Days 2–5", do:"3 more Reels from different angles (BTS, lyric breakdown, process). Repost all UGC."}},
            {id:"lw2", cells:{when:"Week 2", do:"Check Spotify for Artists: saves, playlists, listener cities. Adjust spend to what's working."}}
          ]},
        { type:"table", id:"funnel", hideFor:["dj"], tools:[{kind:"template",label:"Email sign-up sheet",href:"/toolkit/email-sign-up-sheet/"}], title:"Your fan funnel: where are you losing listeners?",
          help:"Fill in your real numbers. The leak is usually between 'heard it once' and 'came back'.",
          gloss:"Brand new? Most of these will be zero or blank, and that's completely normal. Put a real number where you have one, and treat the blanks as your first targets.",
          columns:[
            {key:"metric", label:"Metric", type:"readonly"},
            {key:"num", label:"Your number", type:"text"},
            {key:"bench", label:"Aim for", type:"readonly"}
          ],
          rows:[
            {id:"f1", cells:{metric:"Monthly Reel / Short views", bench:"More than your follower count. Reaching past your followers means reels are working."}},
            {id:"f2", cells:{metric:"Monthly Spotify / JioSaavn / Amazon streams", bench:"Watch the save rate, not the raw number. A 5% or higher save rate is the real signal."}},
            {id:"f3", cells:{metric:"Instagram followers", bench:"A number, not a goal. Reach and saves tell you more than the follower count."}},
            {id:"f4", cells:{metric:"Email list subscribers", bench:"5% of your follower count"}},
            {id:"f5", cells:{metric:"Paying fans (Patreon / merch / tickets)", bench:"1–5% of your email list"}}
          ]},
        { type:"table", id:"distributors", hideFor:["dj"], title:"Distributors compared, so you do not have to go hunting",
          help:"Fees change often, so treat these as rough ranges and check current pricing before you sign. None of these should ever take ownership of your master or your publishing.",
          columns:[
            {key:"name", label:"Distributor", type:"readonly"},
            {key:"cost", label:"Cost in India", type:"readonly"},
            {key:"cut", label:"Takes a cut?", type:"readonly"},
            {key:"best", label:"Best for", type:"readonly"}
          ],
          rows:[
            {id:"ds1", cells:{name:"DistroKid", cost:"~\u20b92,000 to \u20b92,500 a year, unlimited uploads", cut:"No, keep 100%", best:"Artists who release often"}},
            {id:"ds2", cells:{name:"CD Baby", cost:"Fee per release (check current pricing)", cut:"A cut of streaming income", best:"Rare releasers who want a permanent listing"}},
            {id:"ds3", cells:{name:"TuneCore", cost:"Flat annual plan, unlimited releases", cut:"No cut on streaming", best:"Artists releasing often who want one yearly bill"}},
            {id:"ds4", cells:{name:"Amuse", cost:"Paid plans only (free tier closed in 2024)", cut:"A 25% cut if you ever cancel", best:"Phone-first releases once you can pay"}},
            {id:"ds5", cells:{name:"RouteNote", cost:"Free rev-share tier or a paid keep-all tier", cut:"Free tier takes a revenue share", best:"Testing the waters for free"}},
            {id:"ds6", cells:{name:"Believe / Madverse (India)", cost:"Varies, often per release", cut:"Varies", best:"Caller tunes plus JioSaavn and Gaana focus"}}
          ]},
        { type:"info", id:"international", hideFor:["dj"], title:"Reaching listeners outside India", body:[
          "Most international reach starts from choices you make before release, not luck. English or instrumental tracks travel further by default, since the editorial and curator ecosystem reviewing them is bigger. If your sound is settled and the song fits, tag it accordingly.",
          "The curators and editors reviewing your Spotify pitch are not only in India. The same free Spotify for Artists pitch tool is read by genre-specific editorial teams worldwide, so a release pitched correctly can land on a non-Indian editorial playlist regardless of where you're based.",
          "Diaspora cities are usually the easiest first international audience: they already search for Indian-language or Indian-origin artists. Look at where your existing streams and Instagram reach are coming from (Spotify for Artists and Instagram Insights both show listener cities) before spending anything on a new market.",
          "Real case: Prateek Kuhad built his sound and songwriting in India first, self-released and touring locally for years before any international attention. His song 'cold/mess', from a 2018 EP, was named by Barack Obama as one of his favourite songs of 2019, the only Indian artist on that year's list, which led to a signing with Elektra Records (Warner), the first Indian artist to do so, and tours across North America and Europe. The break came after years of a settled, specific sound, not instead of it. Publicly reported, Wikipedia and press.",
          "Don't chase international reach before your identity is settled at home. A confused pitch travels worse than a focused one, sort your identity sentence (see the Identity section) first."
        ] },
        { type:"table", id:"international_routes", hideFor:["dj"], title:"International routes to try",
          help:"Start with one row, not all five. Pick whichever matches where your current listeners already are.",
          columns:[
            {key:"route", label:"Route", type:"readonly"},
            {key:"what", label:"What it is", type:"readonly"},
            {key:"start", label:"Where to start", type:"readonly"}
          ],
          rows:[
            {id:"ir1", cells:{route:"International curator pitching", what:"Playlist curators and blogs outside India, most never see an Indian artist's pitch", start:"[Our Reviewers directory](/reviewers/) (1,100+ curators, most outside India) or SubmitHub"}},
            {id:"ir2", cells:{route:"Spotify editorial, global reach", what:"The same pitch tool as your domestic release, read by genre-specific international editors", start:"Spotify for Artists, pitch 7+ days before release"}},
            {id:"ir3", cells:{route:"Diaspora audience targeting", what:"Indian-origin audiences in cities like London, Toronto or Dubai who already search for Indian artists", start:"Check Spotify for Artists / Instagram Insights for listener cities, then target one with a Reel or pre-save"}},
            {id:"ir4", cells:{route:"International festivals and showcases", what:"Performance slots and travel grants, usually the fastest route to a real international audience", start:"British Council and Goethe-Institut grants (see Support & leverage section)"}},
            {id:"ir5", cells:{route:"YouTube international search", what:"Subtitles and correctly tagged language metadata open your video to non-Hindi/regional search", start:"Add English subtitles and a translated description in YouTube Studio"}}
          ]},
        { type:"table", id:"dj_kit", showIf:{f:"craft",is:["dj","djprod"]}, tools:[{kind:"template",label:"EPK / one-sheet template",href:"/toolkit/one-sheet-example/"}], title:"Your DJ press kit",
          help:"What a promoter actually opens. Keep it to one link.",
          columns:[
            {key:"el", label:"Element", type:"readonly"},
            {key:"status", label:"Status", type:"chips", options:["Done","In progress","Missing"]},
            {key:"link", label:"Link / notes", type:"text"}
          ],
          rows:[
            {id:"dk1", cells:{el:"1 to 2 recent mixes on Mixcloud, 60 minutes, with tracklists"}},
            {id:"dk2", cells:{el:"A 20-minute best-of for people who won't listen to an hour"}},
            {id:"dk3", cells:{el:"A set video, even a phone clip from a real gig with the crowd visible"}},
            {id:"dk4", cells:{el:"Your sound and BPM range in one line"}},
            {id:"dk5", cells:{el:"Gigs played (venues, nights, dates). Empty is fine when you start"}},
            {id:"dk6", cells:{el:"2 press photos"}},
            {id:"dk7", cells:{el:"Tech rider: what you play on (e.g. 2 CDJs + mixer, or the controller you bring)"}},
            {id:"dk8", cells:{el:"Contact and fee range"}}
          ]},
        { type:"info", id:"dj_release", showIf:{f:"craft",is:["djprod"]}, title:"Releasing your own tracks as a DJ-producer", body:[
          "Everything above about distributors, metadata and pitching applies to your own tracks.",
          "Club music is found differently: DJs buy and discover tracks on Beatport, Bandcamp and Traxsource. Check that your distributor delivers to Beatport before your next club release, not all of them do, and ask whether your label name will show (some can no longer register new label names there, so your release appears under a generic name).",
          "Send your track as a promo to DJs who play your sound about 2 weeks before release. A track other DJs play out is worth more than a playlist add.",
          "Play your own tracks in every set and film the reaction. That clip is your release promo."
        ]},
        { type:"checklist", id:"dj_dist_actions", showIf:{f:"craft",is:["dj","djprod"]}, title:"Your DJ action items", items:[
          {id:"dd_mc", text:"Upload your best recent mix to Mixcloud, with the full tracklist"},
          {id:"dd_kit", text:"Finish your DJ press kit above and keep it all behind one link"},
          {id:"dd_radio", text:"Pitch a guest mix to 2 online radio shows or mix series that fit your sound"},
          {id:"dd_bp", text:"Check your distributor delivers to Beatport. If not, decide where your next club track goes", showIf:{f:"craft",is:["djprod"]}},
          {id:"dd_promo", text:"Send your next release as a promo to 10 DJs who play your sound, 2 weeks before it is out", showIf:{f:"craft",is:["djprod"]}}
        ]},
        { type:"checklist", id:"distribution_actions", hideFor:["dj"], title:"Your action items", items:[
          {id:"di_epk", text:"Complete the EPK checklist and identify the single missing element"},
          {id:"di_pre", text:"Complete the pre-release checklist for your next track"},
          {id:"di_compare", showIf:{f:"release_stage",not:["few","lots"]}, text:"Pick your distributor from the table above, based on how often you release and whether you need caller tunes."},
          {id:"di_meta", text:"Audit metadata on existing releases, are composer/lyricist credits correct on all?"},
          {id:"di_funnel", text:"Fill in your fan funnel numbers and find where you're losing listeners"},
          {id:"di_intl", text:"Check Spotify for Artists or Instagram Insights for your top listener cities outside India, pick one and try a single international route from the table above"}
        ]},
        { type:"note", id:"distribution_notes" }
      ]
    },

    /* 5 · RIGHTS ---------------------------------------------------------- */
    {
      id: "rights", name: "Rights",
      plainDJ: "What you can and can't do with other people's music, and how to stay safe online.",
      lessonDJ:{ idea:"As a DJ you play other people's music every night. Know where the lines are so it never costs you.", points:["In clubs, the venue or organiser normally holds the music licences for the night, not you. At weddings and private events, let the organiser handle it.","Never sell, distribute or monetise other people's music: no mixes on Spotify, no paid bootleg downloads.","Online, an automatic claim usually just moves the ad money. A copyright strike is the one that can cost you your channel.","Got a yes for an official remix? Get it in writing before you release anything."] }, tag: "Own what you create. Collect what you're owed.",
      plain: "This is the boring section that quietly pays you for years. The longer you wait to register, the more money slips past you.",
      lesson:{ idea:"The boring paperwork is where artists quietly lose, or keep, real money for years.", points:["IPRS pays you for the composition, PPL for the recording. Register early: money from before you join is slow and hard to claim, and some of it may never reach you.","Content ID claims your song across YouTube and regional apps so you get paid when it's used.","Sign a split sheet BEFORE a collab is released, never after. A 10-minute job that prevents the ugliest fights.","Know the moments you must not sign without a music lawyer: any label deal, any management contract, any big sync."], example:{ k:"The nearly-free, do-it-today version", lead:"A split sheet costs nothing, and registering costs little: IPRS charges a small one-time joining fee, and recordings are registered with PPL directly or through your distributor or label. Royalties from radio, TV sync and app plays are owed to you whether you registered or not, the only difference is whether you can actually collect them, and older money is much harder to claim, so this is a week-one job, not a someday job. It is one of the highest-return afternoons in the whole workbook." } },
      deepen:{ read:[{label:"IPRS & PPL registration guide",href:"/toolkit/iprs-ppl-registration-guide/"},{label:"Register your copyright (IPRS)",href:"/guides/register-music-copyright-iprs-india/"},{label:"Co-writer split sheet",href:"/toolkit/co-writer-split-sheet/"}] },
      blocks: [
        { type:"checklist", id:"iprs", hideFor:["dj"], showIf:{f:"release_stage",not:["nothing"]}, tools:[{kind:"guide",label:"IPRS & PPL registration guide",href:"/toolkit/iprs-ppl-registration-guide/"},{kind:"guide",label:"ISRC & UPC code guide",href:"/toolkit/isrc-upc-code-guide/"}], title:"IPRS · composition royalties (iprs.org)",
          gloss:"IPRS pays you when your song is performed or played in public. PPL (next) pays you for the actual recording. IPRS charges a one-time joining fee (check the current amount on iprs.org) and both then pay you for years. PPL was re-registered as India's copyright society for recordings in June 2026 (RMPL held that role from 2021), so check pplindia.org for how independent artists join right now; many independents are covered through their distributor or label. Under 18 or no PAN yet? You can still keep split sheets and credits now, and register in your own name once you have PAN and a bank account.", items:[
          {id:"ip1", text:"Go to iprs.org and start the membership application"},
          {id:"ip2", text:"Gather documents: Aadhaar/passport, PAN, bank details, sample compositions"},
          {id:"ip3", text:"Pay the one-time joining fee (check the current amount for authors/composers on iprs.org)"},
          {id:"ip4", text:"Register each composition: title, co-writers + splits, ISRC, language"}
        ]},
        { type:"checklist", id:"ppl", hideFor:["dj"], showIf:{f:"release_stage",not:["nothing"]}, title:"PPL · master rights (pplindia.org)", gloss:"UPC is a barcode-style ID for a whole release (a single or EP); your distributor generates it for you.", items:[
          {id:"pp1", text:"Register as a master rights owner at pplindia.org"},
          {id:"pp2", text:"Gather: recording metadata, UPC codes, release dates for all tracks"},
          {id:"pp3", text:"Complete PPL's KYC and membership forms (or confirm your distributor or label already registers your recordings)"}
        ]},
        { type:"checklist", id:"contentid", hideFor:["dj"], showIf:{f:"release_stage",not:["nothing"]}, title:"Distributor · Content ID", items:[
          {id:"ci1", text:"Log in to your distributor dashboard"},
          {id:"ci2", text:"Confirm Content ID is active for all released tracks"},
          {id:"ci3", text:"Confirm Content ID is active for YouTube, and for UGC platforms (Instagram, Facebook) if your distributor offers it"}
        ]},
        { type:"table", id:"lawyer", hideFor:["dj"], tools:[{kind:"contract",label:"Producer agreement",href:"/toolkit/producer-agreement-india/"},{kind:"contract",label:"Artist management agreement",href:"/toolkit/artist-management-agreement/"},{kind:"contract",label:"Sync licensing agreement",href:"/toolkit/sync-licensing-agreement-india/"},{kind:"contract",label:"Publishing admin agreement",href:"/toolkit/publishing-admin-agreement-india/"}], title:"When you must get a music lawyer",
          help:"If any of these is live for you, don't sign before someone qualified reads it.",
          columns:[
            {key:"sit", label:"Situation", type:"readonly"},
            {key:"faced", label:"Facing this?", type:"chips", options:["Yes","No","Soon"]},
            {key:"notes", label:"Notes", type:"text"}
          ],
          rows:[
            {id:"lw1", cells:{sit:"Signing with any label, even 'indie-friendly'. Rights granted here are permanent."}},
            {id:"lw2", cells:{sit:"Any management agreement, check: 15–20% commission, no ownership of masters, exit clause"}},
            {id:"lw3", cells:{sit:"Any sync deal above ₹50,000, check: rights granted, territory, exclusivity period"}},
            {id:"lw4", cells:{sit:"Co-writer / co-producer split disputes. Sign a split sheet BEFORE release, not after."}}
          ]},
        { type:"checklist", id:"first_rights", hideFor:["dj"], showIf:{f:"release_stage",is:["nothing"]}, title:"Before your first release, set rights up right", help:"You have nothing out yet, which is the best possible time to do this: get it right once and every future release inherits it.", tools:[{kind:"contract",label:"Co-writer split sheet",href:"/toolkit/co-writer-split-sheet/"}], items:[
          {id:"fr1", text:"If anyone helped write or produce it, agree the split in writing before you release"},
          {id:"fr2", text:"Lock your artist name spelling now and keep it identical everywhere"},
          {id:"fr3", text:"Plan to register the composition with IPRS and the recording with PPL after release"},
          {id:"fr4", text:"Keep your master. A distributor takes a fee or a share, never ownership"}
        ]},
        { type:"table", id:"rights_audit", hideFor:["dj"], showIf:{f:"release_stage",not:["nothing"]}, tools:[{kind:"contract",label:"Co-writer split sheet",href:"/toolkit/co-writer-split-sheet/"}], title:"Rights audit, your releases",
          columns:[
            {key:"track", label:"Track", type:"text"},
            {key:"iprs", label:"IPRS?", type:"chips", options:["Yes","No"]},
            {key:"ppl", label:"PPL?", type:"chips", options:["Yes","No"]},
            {key:"split", label:"Split sheet?", type:"chips", options:["Yes","No","n/a"]},
            {key:"master", label:"Who owns master?", type:"text"}
          ], rows:5 },
        { type:"fill", id:"rights_q", hideFor:["dj"], title:"", items:[
          {id:"r_unclaimed", label:"Rights I have not yet claimed", long:true},
          {id:"r_uncollected", label:"Estimated uncollected royalties"}
        ]},
        { type:"builder", id:"remix_deal", hideFor:["dj"], title:"Draft a simple remix or sample agreement", file:"remix-sample-agreement",
          help:"Answer a few taps and you get a plain, ready-to-send agreement you can copy or save. This is for a remix or someone sampling your song. A cover, a paid feature, or any label deal needs its own agreement and a lawyer.",
          fields:[
            {id:"orig", kind:"text", label:"Your artist name (the original artist)", ph:"Your name"},
            {id:"other", kind:"text", label:"The other person's name", ph:"Their name"},
            {id:"track", kind:"text", label:"Which track is this about?", ph:"Track title"},
            {id:"use", kind:"chips", label:"What are they making?", options:["A remix","A sample of my song"]},
            {id:"platforms", kind:"chips", label:"Where are they allowed to post it?", options:["Instagram only","Instagram and YouTube","All streaming platforms","Anywhere"]},
            {id:"monet", kind:"chips", label:"Can it be monetised?", options:["No, not on any platform","Yes, and we split earnings","Yes, they keep the earnings"]},
            {id:"split", kind:"chips", label:"If it earns money, my share is", options:["50%","60%","70%","80%","100%"], showIf:{f:"monet", is:["Yes, and we split earnings"]}},
            {id:"credit", kind:"chips", label:"How am I credited?", options:["Full credit to me on every post","Co-credit, both names","Producer-style credit"]},
            {id:"revoke", kind:"chips", label:"Can I pull it down later?", options:["Yes, with 14 days notice","No, permanent once posted"]}
          ],
          template:[
            "REMIX / SAMPLE AGREEMENT",
            "",
            "Between {orig} (the original artist) and {other}.",
            "Track: {track}",
            "What is being made: {use}",
            "",
            "Where it can be posted: {platforms}.",
            "Monetisation: {monet}.",
            {when:{f:"monet", is:["Yes, and we split earnings"]}, text:"If it earns money, {orig} receives {split} of net earnings."},
            "Credit: {credit}.",
            "The new {use} that {other} makes is owned by {other} as a separate recording, and this permission is non-exclusive and personal to {other}.",
            "Ownership: {orig} owns the original song. This permission covers the use described above only and transfers no rights in {orig}'s original song, lyrics or recording.",
            "Ending it: {revoke}.",
            "",
            "Both people agree to the above.",
            "",
            "{orig}: ______________   Date: ________",
            "{other}: ______________   Date: ________",
            "",
            "This is a plain-language starting point, not legal advice. It assumes {orig} owns or controls the original song and does not clear anyone else's rights. For any paid, exclusive, or label deal, get a music lawyer."
          ] },
        { type:"info", id:"dj_rights", showIf:{f:"craft",is:["dj","djprod"]}, title:"Rights, as a DJ", body:[
          "Playing other people's tracks in a club is normal. The public-performance licences for that music (IPRS for songs; PPL or RMPL for recordings; Novex for its own catalogue) are normally held by the venue or the event organiser, not by you. If a venue asks you about licences, ask them to confirm theirs. Weddings are a grey area: a 2023 government notice said fees should not be charged for music at wedding functions, but it was put on hold in late 2024 while a court case continues, so let the organiser handle it.",
          "What you can't do is sell, distribute or monetise other people's music: no DJ mixes on Spotify, no paid downloads of bootlegs, no monetised YouTube sets.",
          "Edits and remixes: playing an unofficial edit is common and rarely enforced, but it is not technically licensed, so keep them out of anything you publish. Releasing an edit, remix or anything with a sample needs written permission from both the label that owns the recording and the publisher that owns the song. Ask the label first; they usually know who the publisher is.",
          {text:"Want to release a cover of a Hindi film or pop song? India has a legal route (Section 31C, statutory licence): the original recording must be at least 5 calendar years old, you send the owner notice and pay royalties in advance at the prescribed rate, you keep the song recognisably the same (no new lyrics), and you label it clearly as a cover. Most distributors also offer cover licensing for releases. Check the current rules on copyright.gov.in before you rely on it.", showIf:{f:"craft",is:["djprod"]}},
          {text:"Your own tracks are different: register them like any song, IPRS for the composition and PPL for the recording. Your gig fees don't need any registration.", showIf:{f:"craft",is:["djprod"]}}
        ]},
        { type:"checklist", id:"deal_audit", showIf:[{f:"release_stage",is:["few","lots","burnt"]}], title:"Audit the deal you already signed", gloss:"You've released through a distributor, so you've agreed to terms. Ten minutes in their dashboard and terms page answers these.", items:[
          {id:"da_term", text:"Term and exclusivity: can you leave any time, and are you allowed to release elsewhere?"},
          {id:"da_cut", text:"Their cut: what % (if any) do they take of streaming, YouTube Content ID and any 'extra' services you ticked?"},
          {id:"da_cid", text:"YouTube Content ID: is it switched on, and is your own channel allowlisted so your own uploads and mixes aren't claimed?"},
          {id:"da_switch", text:"Switching later: if you move distributor, re-release with the same ISRC codes and identical metadata, and stream counts usually carry over. Note your ISRCs and UPCs now."},
          {id:"da_p", text:"The ℗ line and label name: is it your name (or your own label name), not the distributor's?"},
          {id:"da_samples", text:"Samples: does any released track use a sample, a loop you didn't license, or someone else's vocal? If yes, clear it or take it down before it grows"},
          {id:"da_pub", hideFor:["dj"], text:"Publishing outside India: IPRS collects in India and through partner societies abroad. If your songs are streamed a lot outside India, ask your distributor about a publishing administration add-on, which collects songwriter royalties from other countries"}
        ]},
        { type:"checklist", id:"rights_actions", title:"Your action items", items:[
          {id:"ra_iprs", hideFor:["dj"], text:"Register with IPRS if not done (iprs.org). The earlier you join, the less money slips past you."},
          {id:"ra_ppl", hideFor:["dj"], text:"Register with PPL India if not done (pplindia.org)"},
          {id:"ra_isra", hideFor:["dj"], text:"If you sing or perform on recordings, join ISAMRA (formerly ISRA) for your performer royalty (isamracopyright.com)"},
          {id:"ra_cid", hideFor:["dj"], text:"Confirm Content ID active on all released tracks"},
          {id:"ra_split", text:"Create a standard split-sheet template for future collabs (free at songsplits.com)"},
          {id:"ra_audit", hideFor:["dj"], text:"Complete the rights audit table for all existing releases"}
        ]},
        { type:"note", id:"rights_notes" }
      ]
    },

    /* 6 · REVENUE --------------------------------------------------------- */
    {
      id: "revenue", name: "Revenue", tag: "Multiple income streams that stack up over time.",
      plain: "Streaming alone won't pay you. This maps the 7 ways artists actually earn, and which two you could switch on in 90 days.",
      lesson:{ idea:"Streaming alone won't pay your rent. Careers are built on several income streams that build on each other.", points:["There are 7 realistic streams: live, brand, YouTube, sync, direct-fan, teaching, and beat or session work.","Profit-first: know the minimum music must earn you and your yearly cost base, then close the gap on purpose.","You don't need all 7. Pick the 2 you earn nothing from today but could switch on in 90 days.","Measure return per hour, not just rupees. The stream that pays best for your effort is where to lean."], example:{ k:"Real case: The Local Train", lead:"The Local Train built a career with no label. They self-released 'Choo Lo' online where it found a following, grew on India's college-festival circuit, and released their debut album 'Aalas Ka Pedh' in 2015.", rows:[["Formed","Chandigarh, 2008, independent"],["Early releases","Self-released online, later viral on YouTube"],["How they grew","The live college-festival circuit"],["Main income early on","Live shows, not streaming"]], take:"They built it room by room on stage, long before streaming paid anything. For most independent artists the real income is live, teaching and brand work. Streaming is the shop window, not the salary.", alt:"The streams that need zero budget are one student you teach, one open mic, and session or beat work. Pick the one you can start this week without spending a rupee.", altSmall:"Put a small budget behind travel to one good live opportunity, a college fest or a real venue night, the way The Local Train grew. A paid gig close to home beats a boosted post.", src:"Publicly reported (Wikipedia and press)." } },
      deepen:{ read:[{label:"Royalty calculator",href:"/tools/royalty-calculator/"},{label:"How Spotify royalties work in India",href:"/guides/how-much-indian-artists-earn-spotify/"},{label:"Revenue streams checklist",href:"/toolkit/revenue-streams-checklist/"},{label:"Sync licensing in India",href:"/guides/sync-licensing-music-ads-film-india/"}] },
      blocks: [
        { type:"info", id:"dj_money", showIf:{f:"craft",is:["dj","djprod"]}, title:"How DJs actually earn in India", body:[
          "Gig fees: for almost every DJ, this is the main income. Streams barely matter unless you produce.",
          "Brand nights: drinks, fashion and lifestyle brands run sponsored club nights and pop-ups, usually through an events or talent agency. Get to know the agency, not the brand, and send them your one-liner, your best mix and a clip of a full room.",
          "Club nights: opening slots first (often low-paid or unpaid at the start), then paid sets, then a residency, a regular night that pays steadily and builds your name.",
          "Private events: weddings, sangeets, house parties and corporate events usually pay far more than clubs, and big cities like Delhi have a huge wedding season. It is a different crowd and a different set from your club sound, so decide on purpose. Some DJs run both, some keep them under separate names.",
          "Brand nights: drinks, fashion and lifestyle brands book DJs for launches and events. Your Instagram and press kit are the pitch.",
          "Teaching: once you are solid, one-on-one DJ lessons are a real side income.",
          {text:"Your own tracks: streams, Beatport and Bandcamp sales are small at first, but they are what get you booked further from home.", showIf:{f:"craft",is:["djprod"]}}
        ]},
        { type:"fill", id:"dj_rates", showIf:{f:"craft",is:["dj","djprod"]}, title:"Set your rates before someone asks", gloss:"Rates vary a lot by city, venue and following. Ask 2 or 3 DJs a little ahead of you what they charge, and write down your floor so you never decide on the spot.", items:[
          {id:"dr_club", label:"My minimum fee for a club set (₹)"},
          {id:"dr_private", label:"My fee for a private event, 3 to 4 hours (₹)"},
          {id:"dr_free", label:"When I'll play for free, and why (only for reach that really matters)", long:true}
        ]},
        { type:"table", id:"rev_audit", tools:[{kind:"template",label:"Revenue streams checklist",href:"/toolkit/revenue-streams-checklist/"},{kind:"template",label:"Artist finances template",href:"/toolkit/artist-finances-template/"}], title:"Revenue audit: which streams are you running?",
          gloss:"Two that trip people up: 'Sync licensing' = your song placed in a film, ad, show or game. 'Direct fan' = money straight from fans, like Patreon, merch or tickets.",
          columns:[
            {key:"stream", label:"Stream", type:"readonly"},
            {key:"status", label:"Status", type:"chips", options:["Active","Possible","Not yet"]},
            {key:"first", label:"First step to activate", type:"text"},
            {key:"target", label:"Monthly target ₹", type:"text"}
          ],
          rows:[
            {id:"rv1", cells:{stream:"01 · Live Performance"}},
            {id:"rv2", cells:{stream:"02 · Brand Partnerships"}},
            {id:"rv3", cells:{stream:"03 · YouTube"}},
            {id:"rv4", cells:{stream:"04 · Sync Licensing"}},
            {id:"rv5", cells:{stream:"05 · Direct Fan (Patreon / merch)"}},
            {id:"rv6", cells:{stream:"06 · Teaching / Workshops"}},
            {id:"rv7", cells:{stream:"07 · Beat Licensing / Session work"}}
          ]},
        { type:"table", id:"income_audit", tools:[{kind:"tool",label:"Royalty calculator",href:"/tools/royalty-calculator/"},{kind:"template",label:"Annual profit & loss template",href:"/toolkit/annual-profit-loss-template/"}], title:"Income audit: what has actually paid",
          help:"Real numbers from the last 12 months. Log barter at market rate.",
          gloss:"Haven't earned from music yet? Write 0 and move on. This is your starting line, not a score.",
          columns:[
            {key:"cat", label:"Category", type:"readonly"},
            {key:"measure", label:"What to measure", type:"readonly"},
            {key:"amt", label:"Last 12 months ₹", type:"text"},
            {key:"net", label:"Net after costs", type:"text"}
          ],
          rows:[
            {id:"in1", cells:{cat:"Live income", measure:"Gig fees, net of travel/equipment"}},
            {id:"in2", cells:{cat:"Streaming royalties", measure:"DSP + YouTube + PPL/IPRS payouts"}},
            {id:"in3", cells:{cat:"Brand / content", measure:"Paid brand deals + sponsored content"}},
            {id:"in4", cells:{cat:"Teaching / session", measure:"Lessons + session fees"}},
            {id:"in5", cells:{cat:"Other", measure:"Sync, merch, crowdfunding, grants"}},
            {id:"in6", cells:{cat:"TOTAL", measure:""}}
          ]},
        { type:"fill", id:"profit_first", title:"Profit-first goal setting", items:[
          {id:"pf1", label:"What is the minimum music must earn (net of costs) to keep you in the game?"},
          {id:"pf2", label:"What is your total annual cost base? (production, distribution, gear, travel, marketing)"},
          {id:"pf3", label:"Which income stream gives the best return per hour of effort?"},
          {id:"pf4", label:"If you need ₹___ / year and currently earn ₹___, the gap is ₹___. What closes it?", long:true}
        ]},
        { type:"info", id:"teaching_how", showIf:{f:"archetype",is:["noncommercial"]}, title:"Teaching and session work: the steady income most composers ignore", body:[
          "For a non-commercial artist, teaching and session or composing work is usually the reliable monthly income that funds the art. Treat it as a stream, not a side thing.",
          "Set a clear rate: per hour for teaching, per track or per day for sessions. Price for your time, and raise it as you book out.",
          "Where it comes from: your own network and socials, music schools, local studios needing session players, and other artists needing a composer or arranger. One steady student or a regular session client beats chasing virality."
        ]},
        { type:"fill", id:"teaching_plan", showIf:{f:"archetype",is:["noncommercial"]}, title:"", items:[
          {id:"teach_rate", label:"My teaching or session rate (per hour, or per track)"},
          {id:"teach_where", label:"3 places I can find students or session work this month", long:true}
        ]},
        { type:"checklist", id:"revenue_actions", title:"Your action items", items:[
          {id:"re_audit", text:"Complete the revenue audit, mark each of the 7 streams Active / Possible / Not yet"},
          {id:"re_calc", text:"Calculate your total music income for the last 12 months"},
          {id:"re_two", text:"Identify 2 streams you earn zero from now but could activate in 90 days"},
          {id:"re_brand", text:"Research 1 brand whose audience overlaps yours, find their marketing lead on LinkedIn"},
          {id:"re_target", text:"Set a 6-month revenue target, broken down by stream"}
        ]},
        { type:"note", id:"revenue_notes" }
      ]
    },

    /* 6b · MONEY & TAX -------------------------------------------------- */
    {
      id: "money", name: "Money & tax in India", tag: "Get paid properly, bill it right, keep what you earn.",
      plain: "Earning is half the job. Billing it correctly and not losing it to avoidable tax mistakes is the other half.",
      lesson:{ idea:"The artists who keep their money are the ones with a boring, simple system, not the ones who earn the most.", points:["Your money arrives from distributors, brands, venues and rights bodies. Each needs a clean invoice and a record, or it gets messy fast.","GST and TDS are not optional once you cross the thresholds, and getting them wrong costs more than getting help.","One bank account for music, one sheet, and saved invoices now saves you a painful year-end later."], example:{ k:"The real numbers to know", lead:"Two tax lines quietly arrive as your music income grows. When a brand pays you, it deducts TDS (1% to 10% depending on the kind of work: often 1-2% for content or event contracts, 10% for professional fees and royalties) that you claim back when you file. Once your yearly income crosses ₹20 lakh (₹10 lakh in special-category states like much of the North-East), GST registration becomes mandatory for services. Neither is optional once you cross the line, and getting it wrong costs more than getting help. A free bank account for music, a free Google Sheet, and a phone folder of invoice photos is the whole system.", src:"TDS section 194J and GST service thresholds, India, 2026." } },
      blocks: [
        { type:"info", title:"The money basics nobody teaches Indian artists", body:[
          "You get paid two ways: platforms and rights bodies deposit royalties to your linked bank account, and brands, venues and labels pay you against an invoice.",
          "To receive money you need a PAN and a bank account in your artist or legal name. Distributors, IPRS and PPL all ask for these.",
          "Brands, labels and event companies often deduct TDS (tax deducted at source) before paying you: around 10% on professional fees and royalties, often 1-2% on content or event contracts. That is not lost money. You claim it back when you file your return, so always keep the TDS certificate or the Form 26AS entry.",
          "GST is separate. You register for GST once your income from services crosses about ₹20 lakh in a year. Below that you usually do not charge it. Once registered, you add GST to your invoices to brands and venues.",
          "None of this needs a CA on day one. It needs a habit: invoice every paid job, save every invoice, and log every payment in one place."
        ]},
        { type:"checklist", id:"money_setup", title:"Set yourself up to get paid", tools:[{kind:"template",label:"Invoice template",href:"/toolkit/invoice-template-india/"},{kind:"template",label:"Artist finances template",href:"/toolkit/artist-finances-template/"}], items:[
          {id:"mo1", text:"PAN linked to a bank account in your artist or legal name"},
          {id:"mo2", text:"Bank details added to your distributor, IPRS and PPL accounts"},
          {id:"mo3", text:"A simple invoice template ready: your name, PAN, their details, amount, GST if registered, an invoice number and date"},
          {id:"mo4", text:"One place to log every payment in and out (a sheet is enough)"},
          {id:"mo5", text:"A folder for every invoice you send and every TDS certificate you receive"}
        ]},
        { type:"table", id:"tax_thresholds", title:"GST and TDS: the thresholds that matter",
          help:"Thresholds and rates change, so confirm with a CA once you earn consistently. This is the shape of it, not tax advice.",
          columns:[
            {key:"thing", label:"What", type:"readonly"},
            {key:"rule", label:"The rough rule", type:"readonly"},
            {key:"do", label:"What you do", type:"readonly"}
          ],
          rows:[
            {id:"tx1", cells:{thing:"GST registration", rule:"Register once service income crosses about ₹20 lakh a year", do:"Below it, do not charge GST. Above it, register and add GST to brand and venue invoices"}},
            {id:"tx2", cells:{thing:"TDS on your payments", rule:"Brands, labels and event companies deduct 1% to 10% before paying", do:"Keep the certificate and claim it back when you file your return"}},
            {id:"tx3", cells:{thing:"Income tax", rule:"All your music income is taxable, royalties included", do:"File a return every year once you earn; a CA is worth it once income is steady"}},
            {id:"tx4", cells:{thing:"Records", rule:"You must be able to show what you earned and spent", do:"Keep invoices, bank statements and receipts for at least six years"}}
          ]},
        { type:"info", id:"dj_paper", showIf:{f:"craft",is:["dj","djprod"]}, title:"Paperwork for paid gigs", body:[
          "Get every paid booking confirmed in writing, even a WhatsApp message that states the fee, date, set time and payment terms. The builder below turns that into a one-page agreement.",
          "Ask for an advance (often 50%) on private events and weddings, with the balance before you play. Agree what happens if the event is cancelled.",
          "Event companies often deduct TDS (frequently 1-2% on contract work) before paying. Keep the certificate and claim it when you file.",
          "GST: you need to register once your yearly income from services crosses ₹20 lakh (₹10 lakh in a few states). A busy wedding season can get you there faster than you think, so track your total."
        ]},
        { type:"builder", id:"gig_contract", showIf:{f:"craft",is:["dj","djprod"]}, title:"Draft a simple gig agreement", file:"gig-agreement",
          help:"Fill in the booking details and you get a one-page agreement to send the promoter or client. This is a plain starting point, not legal advice.",
          fields:[
            {id:"dj", kind:"text", label:"Your artist name", ph:"Artist name"},
            {id:"client", kind:"text", label:"Who is booking you (promoter, venue or client)", ph:"Name / company"},
            {id:"event", kind:"text", label:"Event, venue and date", ph:"e.g. Saturday night at ___, 14 Feb"},
            {id:"set", kind:"text", label:"Set time and length", ph:"e.g. 11:30 pm to 1:00 am"},
            {id:"fee", kind:"text", label:"Fee (₹)", ph:"e.g. 25,000"},
            {id:"adv", kind:"chips", label:"Advance", options:["No advance","25% in advance","50% in advance","100% in advance"]},
            {id:"cancel", kind:"chips", label:"If they cancel", options:["Advance is kept","Full fee is paid within 7 days of the event date","Advance kept if cancelled within 7 days of the event"]},
            {id:"extras", kind:"chips", label:"Travel and hospitality", options:["Covered by the client","Included in the fee","Not applicable"]},
            {id:"rec", kind:"chips", label:"Can they record or stream your set?", options:["No","Yes, for social clips with credit","Yes, full recording with credit"]}
          ],
          template:[
            "GIG AGREEMENT",
            "",
            "Between {dj} (the artist) and {client} (the client).",
            "Event: {event}.",
            "Performance: {set}.",
            "Fee: ₹{fee}, plus GST if applicable. Payment: {adv}, balance on or before the performance date.",
            "Cancellation by the client: {cancel}.",
            "Travel and hospitality: {extras}.",
            "Recording and streaming: {rec}.",
            "The artist will arrive in time for a line check and play the agreed set. The client provides working equipment as agreed in the artist's tech rider and holds the music licences for the event.",
            "",
            "{dj}: ______________   Date: ________",
            "{client}: ______________   Date: ________",
            "",
            "This is a plain-language starting point, not legal advice. For large fees, tours or exclusive deals, have a lawyer review it."
          ] },
        { type:"checklist", id:"money_actions", title:"Your action items", items:[
          {id:"mo_inv", text:"Make your invoice template now, even if you have not billed anyone yet"},
          {id:"mo_log", text:"Start one money sheet and enter your last three payments"},
          {id:"mo_ca", text:"If you earned over a few lakh last year, book one call with a CA"}
        ]}
      ]
    },

    /* 7 · SOCIAL ---------------------------------------------------------- */
    {
      id: "social", name: "Social media", tag: "Platforms as distribution, not performance.",
      plain: "You're not 'posting content'. You're choosing how your music spreads. Figure out which engine you're underusing.",
      lesson:{ idea:"Treat platforms as distribution, not performance. You're not posting for applause, you're choosing how your music travels.", points:["Music spreads six ways: platform recommendations, editorial, social trends, peer word-of-mouth, media, and live conversion. Find the one you're most underusing.","Saves and shares matter more than likes. Study which posts got saved, and make more of those.","In India, don't default to Instagram-only. ShareChat, Moj, Josh and WhatsApp Channels carry real regional-language reach.","Community beats broadcast: genuine comments, peer relationships and a mailing list outlast any single viral moment."] },
      deepen:{ watch:true, read:[{label:"Pitch music blogs & press",href:"/guides/pitch-music-blogs-press-india/"}] },
      blocks: [
        { type:"info", id:"dj_social", showIf:{f:"craft",is:["dj","djprod"]}, title:"What works on social for DJs", body:[
          "Post the floor, not just the booth: 15 to 30 second clips of the crowd reacting to a drop or a transition.",
          "Tag the venue and the promoter every time. They repost, and that is how other promoters see you.",
          "Copyrighted tracks get muted on Instagram and YouTube. Keep clips short, use your own productions where you can, and put full sets on Mixcloud.",
          "Easy repeatable posts: a transition you are proud of, new tracks you just bought, your next gig with the date, and a set recap the morning after."
        ]},
        { type:"table", id:"spread", title:"How music actually spreads",
          help:"Six ways songs travel. Which are you actually using?",
          gloss:"'Platform recommendations' = Spotify or YouTube suggesting you to new listeners automatically. 'Editorial' = a real human putting you on a playlist or writing about you. 'Peer' = one person sending your song to another.",
          columns:[
            {key:"mech", label:"Mechanism", type:"readonly"},
            {key:"using", label:"Using it?", type:"chips", options:["Yes","A bit","No"]},
            {key:"now", label:"What you do now", type:"text"},
            {key:"change", label:"One change", type:"text"}
          ],
          rows:[
            {id:"m1", cells:{mech:"Platform recommendations (Spotify / YouTube suggesting you)"}},
            {id:"m2", cells:{mech:"Editorial placement (playlist, press feature)"}},
            {id:"m3", cells:{mech:"A trend catches on (Reel audio, meme)"}},
            {id:"m4", cells:{mech:"Peer recommendation (word of mouth, WhatsApp)"}},
            {id:"m5", cells:{mech:"Media coverage (Wild City, Rolling Stone India)"}},
            {id:"m6", cells:{mech:"Live conversion (show attendee → fan)"}}
          ]},
        { type:"fill", id:"spread_q", title:"", items:[
          {id:"underinvested", label:"Which mechanism am I most underinvested in?"}
        ]},
        { type:"table", id:"content_audit", title:"Content audit: your last 20 posts",
          gloss:"Don't have 20 posts yet? Fill in whatever you've got, even 2 or 3, and leave the rest.",
          columns:[
            {key:"post", label:"Post", type:"readonly"},
            {key:"desc", label:"Describe it + platform", type:"text"},
            {key:"why", label:"Why it worked / flopped", type:"text"}
          ],
          rows:[
            {id:"ca1", cells:{post:"Top post 1"}},
            {id:"ca2", cells:{post:"Top post 2"}},
            {id:"ca3", cells:{post:"Top post 3"}},
            {id:"ca4", cells:{post:"Lowest post 1"}},
            {id:"ca5", cells:{post:"Lowest post 2"}},
            {id:"ca6", cells:{post:"Lowest post 3"}}
          ]},
        { type:"fill", id:"content_q", title:"", items:[
          {id:"top_common", label:"What do my top posts have in common?", long:true},
          {id:"low_common", label:"What do my lowest posts have in common?", long:true}
        ]},
        { type:"table", id:"community", tools:[{kind:"template",label:"Social media calendar",href:"/toolkit/social-media-calendar/"},{kind:"template",label:"Marketing routine checklist",href:"/toolkit/marketing-routine-checklist/"}], title:"5 community actions this week",
          columns:[
            {key:"act", label:"Action", type:"readonly"},
            {key:"done", label:"Done?", type:"check"},
            {key:"notes", label:"Notes", type:"text"}
          ],
          rows:[
            {id:"cm1", cells:{act:"Attend one open mic in your city, even if not performing. Watch, meet, connect."}},
            {id:"cm2", cells:{act:"Share another artist's post with genuine commentary (a comment that shows you listened)"}},
            {id:"cm3", cells:{act:"Identify 5 artists at your stage. Reach out to one, not to ask for anything, to start a peer relationship."}},
            {id:"cm4", cells:{act:"Propose one collab with an artist whose audience overlaps yours but doesn't know you yet"}},
            {id:"cm5", cells:{act:"Start a mailing list or a WhatsApp Channel, even 10 subscribers. Email and WhatsApp reach fans directly, not waiting to be recommended."}}
          ]},
        { type:"checklist", id:"social_actions", title:"Your action items", items:[
          {id:"so_mech", text:"Complete the mechanics table, find your most underused mechanism"},
          {id:"so_audit", text:"Audit your last 20 posts, note which content gets saved vs just liked"},
          {id:"so_one", text:"Choose 1 platform to go deeper on this month"},
          {id:"so_cal", text:"Pick 3 post types and the days and times you will post them for the next 4 weeks"}, {id:"so_cal2", text:"Add one India-first app that fits your language (ShareChat, Moj, Josh or WhatsApp Channels) alongside Reels and Shorts"},
          {id:"so_email", text:"Start your email list today (Mailchimp or Kit, formerly ConvertKit, free tier)"}
        ]},
        { type:"note", id:"social_notes" }
      ]
    },

    /* 7b · SPENDING TO GROW --------------------------------------------- */
    {
      id: "spend", name: "Spending to grow",
      plainDJ: "Where a DJ's money actually goes, and what to skip.",
      lessonDJ:{ idea:"For a DJ, money goes into the music and gear you actually need, not ads.", points:["Buy the music you play before anything else.","Don't buy gear until free software and a month of practice show you what's missing.","A good set video from a real night does more than any boosted post."] }, tag: "When and how to put money behind your music, without wasting it.",
      plain: "Ads do not make a weak song work. They pour fuel on a song that is already connecting. Spend only when you have signal.",
      lesson:{ idea:"Paid promotion is an amplifier, not a plan. If a song is not getting saved and shared for free, money will not fix it.", points:["Promote the song people already save and send to friends, never the one you are hoping will catch.","Start tiny, measure the cost of each save or follower, and never put more money behind a loser.","Most of your growth should still be free. Treat paid as the last 20%, not the first move."], example:{ k:"The free, do-it-today version", lead:"If a song is not getting saved and shared for free, paid promotion will not fix it. Skip paid entirely until something is already working on its own. When you do test, start tiny, split a small budget across a few songs, and only put more behind the one with the lowest cost per save. Paid is the last 20%, never the first move, and never money you cannot afford to lose." } },
      blocks: [
        { type:"info", hideFor:["dj"], title:"Where artist ad money actually goes", body:[
          "You told us your promo budget at the start, so here is the honest version of what it can and cannot do.",
          "Paid promotion is for amplifying proof. First you find a song that earns saves and shares on its own, then you spend to put it in front of more of the right people.",
          "The one rule that saves the most money: never scale a loser. If a small test spends badly, stop and change the song or the creative. Do not spend more into it."
        ]},
        { type:"info", id:"burnt_recover", hideFor:["dj"], showIf:{f:"release_stage",is:["burnt"]}, title:"If you already paid for something that didn't work", body:[
          "The clearest red flag, before you pay anyone again: a guaranteed playlist placement, follower count or stream count. No legitimate curator or platform guarantees acceptance, because real curators say no to most pitches. Guaranteed numbers are either bots, which can get your release taken down for violating Spotify's own rules, or fake engagement that does nothing for your real career.",
          "If a card or UPI payment went to a service that never delivered what it promised in writing, most banks allow a dispute or chargeback within a window after the transaction, commonly around 120 days, confirm your exact window with your bank. Keep the original payment proof and whatever promise they made in writing: an email, a DM, a landing page screenshot.",
          "Before paying anyone again: search their name plus 'scam' or 'reviews' first, ask if they'll name a real artist you can message directly, and never pay for guaranteed streams, followers or playlist adds. Pitching real curators yourself, for free, through our reviewer database, is still the better route, and it is exactly what the free tools on this site are for."
        ]},
        { type:"info", id:"dj_spend", showIf:{f:"craft",is:["dj"]}, title:"Where a DJ's money goes first", body:[
          "Your music: buy the tracks you play. It is your instrument.",
          "Gear only when you have outgrown free software. A controller you actually use beats club gear you can't afford.",
          "One good set video from a real night, filmed by a friend, does more than any boosted post.",
          "Skip paid ads for your mixes. Promoters book from word of mouth, the rooms you have played and a strong press kit."
        ]},
        { type:"table", id:"spend_options", hideFor:["dj"], title:"Where to spend, and what to expect",
          help:"Start with a tiny test on each before committing. Watch cost per save or per new follower, not raw reach.",
          columns:[
            {key:"where", label:"Where", type:"readonly"},
            {key:"for", label:"Good for", type:"readonly"},
            {key:"watch", label:"What to watch", type:"readonly"}
          ],
          rows:[
            {id:"sp1", cells:{where:"Instagram and Facebook ads", for:"Pushing your best reel to new listeners, driving pre-saves and profile visits", watch:"Cost per save or per profile visit; kill it if it climbs"}},
            {id:"sp2", cells:{where:"YouTube ads", for:"Music videos and lyric videos, building long-term search and views", watch:"Cost per view and whether watch-through holds up"}},
            {id:"sp3", cells:{where:"Playlist pitch services (SubmitHub, Groover)", for:"Getting your track in front of curators quickly", watch:"Pitch our free reviewer database first, pay only to go wider"}},
            {id:"sp4", cells:{where:"Boosting a proven reel", for:"A reel that already beat your follower count for free", watch:"Only boost what already worked organically"}}
          ]},
        { type:"checklist", id:"spend_ready", hideFor:["dj"], title:"Only spend when you can tick all of these", items:[
          {id:"sr1", text:"The song is already getting saves and shares with no money behind it"},
          {id:"sr2", text:"Your profile and pre-save link are set up so new people have somewhere to land"},
          {id:"sr3", text:"You can afford to lose the test amount and still learn from it"},
          {id:"sr4", text:"You know which number tells you it worked (cost per save or per follower)"}
        ]},
        { type:"checklist", id:"spend_actions", hideFor:["dj"], title:"Your action items", items:[
          {id:"sp_pick", text:"Pick the one song that already earns saves for free"},
          {id:"sp_test", text:"Run one small test on Instagram ads to pre-saves, with a tiny daily cap"},
          {id:"sp_stop", text:"Write down your cost-per-save target and your stop number before you start"}
        ]}
      ]
    },

    /* 8 · LIVE & NETWORKING ---------------------------------------------- */
    {
      id: "live", name: "Live & networking", tag: "Perform strategically. Build relationships that compound.",
      plain: "One good show and one real relationship can move your career more than 50 posts. Plan both deliberately.",
      lesson:{ idea:"One great show and one real relationship can move your career more than fifty posts.", points:["Play strategically. Which past show actually opened doors, and why? Do more of that, not just any gig.","Relationships compound: follow up within 48 hours, referencing the real conversation, or the moment is wasted.","Before any collaboration, agree credits, splits, promo and who owns the master. In writing, up front.","Warm rooms convert: give a live audience one clear next step, follow, save, or join the mailing list."], example:{ k:"Real case: When Chai Met Toast", lead:"When Chai Met Toast formed in Kochi in 2015-16, an independent English-language indie-folk band with no label behind them. They built their audience the hard way, one live show at a time.", rows:[["Formed","2015-16, Kochi, Kerala, independent"],["Touring","300+ live shows in their first 4 years"],["Breakthrough show","Sold out The Garage, London"],["Recognition","Spotify RADAR India feature; track in VH1 India's Top 50; song in the trailer for Farhan Akhtar's film Jee Le Zaraa (2021)"]], take:"No label, just a relentless live calendar and real relationships built one show at a time. The touring built the audience that made everything after possible.", src:"Publicly reported (Rolling Stone India, Forbes India and Wikipedia)." } },
      deepen:{ cityLinks:true, compare:true, read:[{label:"Upcoming shows & festivals",href:"/live/"},{label:"Book live gigs (guide)",href:"/guides/book-live-gigs-independent-band-india/"},{label:"Show-booking email template",href:"/toolkit/show-booking-email-template/"}] },
      blocks: [
        { type:"fill", id:"live_review", title:"Your live strategy: last 12 months", gloss:"No shows yet? Put 0 and skip to the plan below. Everyone starts at zero.", items:[
          {id:"lv_shows", label:"Total live shows played"},
          {id:"lv_fee", label:"Average fee per show (₹)"},
          {id:"lv_income", label:"Total live income this year (₹)"},
          {id:"lv_open", label:"Which shows opened new opportunities, and why?", long:true},
          {id:"lv_impact", label:"Which show had the most career impact so far, and why?", long:true}
        ]},
        { type:"info", id:"dj_booked", showIf:{f:"craft",is:["dj","djprod"]}, title:"How DJs actually get booked", body:[
          "Promoters and collectives book most DJ nights, not venues. Find the 5 nights in your city that play your sound, go to them, and get to know the people running them before you ever pitch.",
          "The pitch: one short message, your 20-minute best-of plus your best Mixcloud mix, your sound in one line, and the exact slot you want (the opener if they don't know you yet, a better slot if they do).",
          "The opening slot is an audition. Play for the room and the headliner, build the energy slowly, and never play the headliner's big tracks.",
          "Show up early, bring your USB plus a backup, and thank the promoter the next day. Reliability gets you rebooked more than skill does.",
          "Real case: Lush Lata, a New Delhi DJ-producer, came up as part of Coven Code, a femme DJ collective. In 2023 she played Panorama Bar in Berlin at CTM Festival, reported as the first Indian woman to play there, and curated a compilation for India's Boxout.fm, then the scene's main online radio (it stopped regular broadcasts in 2022 and is being rebuilt). Her collective and that radio were part of how she got heard (publicly reported, Rolling Stone India)."
        ]},
        { type:"table", id:"dj_ladder", showIf:{f:"craft",is:["dj","djprod"]}, tools:[{kind:"venues",label:"Browse venues in your city",href:"/venues/{city}/"}], title:"Your DJ gig ladder",
          help:"Most DJs climb these in order. Mark where you are and name your next target.",
          columns:[
            {key:"rung", label:"Rung", type:"readonly"},
            {key:"status", label:"Me", type:"chips", options:["Been there","Here now","Aiming for"]},
            {key:"target", label:"My target (name the night or venue)", type:"text"}
          ],
          rows:[
            {id:"dl1", cells:{rung:"1 · Anywhere: house parties, college events, friends' nights (record them)"}},
            {id:"dl2", cells:{rung:"2 · Opening slots at local club nights (the early warm-up)"}},
            {id:"dl3", cells:{rung:"3 · Paid sets for promoters and collectives in your sound"}},
            {id:"dl4", cells:{rung:"4 · A residency: the same night, every week or month"}},
            {id:"dl5", cells:{rung:"5 · Headline and travel: other cities and festivals"}}
          ]},
        { type:"info", id:"dj_to_artist", showIf:{f:"craft",is:["djprod"]}, title:"Booked as a DJ, not yet for your own songs?", body:[
          "This is the most common gap for DJs who also write. Club promoters book you to keep a dance floor moving, and that is a different job from performing your own music. To get booked as an artist, you need a different show, a different pitch and often different people.",
          "Smuggle your songs into the DJ gigs you already have: play 2 or 3 of your own tracks in every set and say it on the mic once ('this one's mine'). Film the room when it lands. That clip is your proof that people respond to your music, not just your selection.",
          "Build a hybrid set: a DJ set where you play guitar, sing or play another instrument live over your own tracks. It is a show no other DJ in the room can offer, and it is the easiest bridge from DJ to artist because promoters can still book it as a DJ slot.",
          "Pitch the right rooms for your originals: indie and gig venues, showcase nights, singer-songwriter and live-music series, college fests, and opening slots for touring indie artists in your sound. These are booked by different people from club nights, so build a separate list.",
          "Have enough to play: you need roughly 30 minutes of your own material for an artist slot. Until you do, the hybrid set is your artist set.",
          "Use your audience as proof: bookers take a chance on originals when they can see people already know you. Send your mix-channel numbers, your listener cities, and a clip of a crowd reacting to your own track.",
          "Price it honestly: early artist slots may pay less than your DJ gigs. Keep DJing for income and treat the first artist slots as an investment in being booked for your own name."
        ]},
        { type:"info", id:"hybrid_tech", showIf:{f:"craft",is:["djprod"]}, title:"The tech for a hybrid set", body:[
          "Start simple: a DJ set where you sing over instrumentals of your own tracks. Use stems or instrumental versions in Rekordbox or Serato so your vocal sits on top cleanly.",
          "If you want effects and loops on your voice, run the mic through a small vocal processor or a laptop with Ableton Live, and keep the chain short enough to set up in 10 minutes.",
          "Use in-ear monitors (even wired earphones on a cheap headphone amp to start) so you can hear yourself over a loud club.",
          "Write a one-page tech rider: your decks/controller setup, one vocal mic (SM58 or similar) on a stand, a monitor or in-ear feed, and the inputs you need on the mixer. Send it with every booking."
        ]},
        { type:"info", id:"delhi_rooms", showIf:[{f:"craft",is:["dj","djprod"]},{f:"artist_city",is:["delhi"]}], title:"Delhi NCR: where to take your sound and your originals", body:[
          "Checked in December 2026 from public listings. Nights move and venues close, so look at each one's latest posts before you pitch, and go to a night before you ask to play it.",
          "Club nights and collectives in electronic music: Future Funk (leftfield, acid and breaks, usually at Auro in Hauz Khas, also Dvara and Summer House Cafe), Nightvibe (nights at Odella, Summer House and Dirty Good), Alt Baithak (a young collective playing unreleased electronic music, @altbaithak, anniversary rave at Mool), Kaagazz Raat (a monthly genre-fluid, no-Bollywood night at Chica), Earth Tapes (techno at Auro), and Room XO in Gurugram (house and techno, books local openers).",
          "Rooms for your own music and hybrid sets: Depot48 in GK2 (Delhi's main room for original music; its Kati Patang Trial Room is a collaboration showcase), Wednesday Live at Summer House Cafe (a weekly indie and singer-songwriter night), Auro (books live electronic acts), Mool in South Ext II (a DIY basement space with a public hosting form), and ONNO Collective's 'Sonic Distortions' nights at Method (experimental live sets and debuts).",
          "Mixes and radio: New Delhi Community Radio runs open decks at its events and takes listener mixes (@newdelhicommunityradio), and KISSA In-Store Radio streams sets from the Antariksh Records store in Gurugram.",
          "Labels taking electronic demos: Qilla Records (Delhi, melodic and minimal techno; check the demo address on its latest posts) and Krunk Kulture (Mumbai, demo form on krunklive.com/label). Send one finished track with a private link, never an attachment."
        ]},
        { type:"fill", id:"orig_set", showIf:{f:"craft",is:["djprod"]}, title:"Your artist set", items:[
          {id:"os_songs", label:"Your own songs you could perform today (how many minutes in total?)", long:true},
          {id:"os_hybrid", label:"Your hybrid idea: what will you play or sing live over which tracks?", long:true},
          {id:"os_rooms", label:"5 places that book original music in your city that would fit you", long:true}
        ]},
        { type:"checklist", id:"orig_actions", showIf:{f:"craft",is:["djprod"]}, title:"From DJ to artist: action items", items:[
          {id:"oa_smuggle", text:"Play 2 or 3 of your own tracks in every DJ set this month, and say on the mic that they're yours"},
          {id:"oa_clip", text:"Get a friend to film the room when your own track plays, at least 2 clips"},
          {id:"oa_hybrid", text:"Build and rehearse one 20 to 30 minute hybrid set with live guitar, vocals or another instrument over your tracks"},
          {id:"oa_pitch", text:"Pitch your hybrid or original set to 3 places that book original music, with your clips and your audience numbers"},
          {id:"oa_ask", text:"Ask one promoter who already books you as a DJ to try your hybrid set on a night that suits it"}
        ]},
        { type:"table", id:"live_plan", hideFor:["dj"], tools:[{kind:"venues",label:"Browse venues in your city",href:"/venues/{city}/"},{kind:"outreach",label:"Show-booking email template",href:"/toolkit/show-booking-email-template/"},{kind:"template",label:"Booking advance sheet",href:"/toolkit/booking-advance-sheet/"}], title:"Next 6 months: your live plan",
          columns:[
            {key:"venue", label:"Venue / festival", type:"text"},
            {key:"type", label:"Type", type:"chips", options:["open mic","support","headline","festival"]},
            {key:"date", label:"Target date", type:"text"},
            {key:"angle", label:"Your pitch angle", type:"text"}
          ], rows:3 },
        { type:"table", id:"collab", hideFor:["dj"], tools:[{kind:"contract",label:"Co-writer split sheet",href:"/toolkit/co-writer-split-sheet/"},{kind:"contract",label:"Producer agreement",href:"/toolkit/producer-agreement-india/"}], title:"Before you collaborate: what to agree",
          help:"Agree these BEFORE you start, not after the song is done.",
          columns:[
            {key:"item", label:"Item to agree", type:"readonly"},
            {key:"status", label:"Status for your next collab", type:"text"}
          ],
          rows:[
            {id:"co1", cells:{item:"Credits, how it's billed ('ft.' vs '×' vs co-production)"}},
            {id:"co2", cells:{item:"Royalty split: default 50/50, adjusted for real contribution. Use songsplits.com."}},
            {id:"co3", cells:{item:"Promo commitment, both post, both tag, agreed platforms and date"}},
            {id:"co4", cells:{item:"Who owns the master, usually producer / lead artist unless agreed"}},
            {id:"co5", cells:{item:"Release timeline, agree a date range before you start"}}
          ]},
        { type:"table", id:"followup", tools:[{kind:"template",label:"Contact directory template",href:"/toolkit/contact-directory-template/"}], title:"Networking follow-up system",
          help:"The follow-up is where the value is. Log every meaningful contact.",
          columns:[
            {key:"name", label:"Contact", type:"text"},
            {key:"ctx", label:"Where/how you met", type:"text"},
            {key:"date", label:"Date", type:"text"},
            {key:"sent", label:"Follow-up sent?", type:"chips", options:["Yes","No"]},
            {key:"next", label:"Next step", type:"text"}
          ], rows:5 },
        { type:"checklist", id:"live_actions", title:"Your action items", items:[
          {id:"li_dj", showIf:{f:"craft",is:["dj","djprod"]}, text:"List the 5 nights or collectives in your city that play your sound, and go to 2 of them this month"},
          {id:"li_venues", text:"List 10 venues in your city you haven't played but should, research their booking contact"},
          {id:"li_fests", text:"Research 3 festivals with open submissions in your genre, note their windows"},
          {id:"li_collab", text:"Reach out to 1 artist for a co-bill or collab (be specific in your ask)"},
          {id:"li_log", text:"Start logging every meaningful contact in the table above"},
          {id:"li_48", text:"Follow up within 48 hours on any industry conversation, reference the actual conversation"}
        ]},
        { type:"note", id:"live_notes" }
      ]
    },

    /* 9 · SCALE & TEAM ---------------------------------------------------- */
    {
      id: "team", name: "Scale & team", tag: "Infrastructure to grow beyond what you can do alone.",
      plain: "You can't do everything forever. Map who's on your team, who's missing, and what you can hand off first.",
      lesson:{ idea:"You can't do everything forever. Growth comes from building the infrastructure to do less of the wrong work.", points:["Map your team and the gaps. The first hire is usually whatever admin task steals the most music-making time.","Know where each person is found: engineers via credits and test tracks, collaborators via shows and DMs, managers usually find you when you're visible and consistent.","With a manager, check: are you a priority artist on their roster, or portfolio filler?","One system that saves you 2+ hours a week (templates, a scheduler, an asset folder) buys back creative time."] },
      deepen:{ read:[{label:"Media 101",href:"/toolkit/media-101-guide-india/"},{label:"Working with publicists",href:"/toolkit/publicists-101-guide-india/"}] },
      blocks: [
        { type:"table", id:"team_state", tools:[{kind:"contract",label:"Artist management agreement",href:"/toolkit/artist-management-agreement/"},{kind:"template",label:"Personnel / team doc",href:"/toolkit/personnel-doc/"}], title:"Your team: current state",
          columns:[
            {key:"role", label:"Role", type:"readonly"},
            {key:"person", label:"Person (or vacant)", type:"text"},
            {key:"does", label:"What they do for you", type:"text"},
            {key:"ok", label:"Working?", type:"chips", options:["Yes","No","n/a"]},
            {key:"gap", label:"Gap?", type:"text"}
          ],
          rows:[
            {id:"tm1", cells:{role:"Manager"}},
            {id:"tm2", cells:{role:"Booking agent"}},
            {id:"tm3", cells:{role:"PR / press contact"}},
            {id:"tm4", cells:{role:"Social media"}},
            {id:"tm5", cells:{role:"Mixing engineer"}},
            {id:"tm6", cells:{role:"Mastering engineer"}},
            {id:"tm7", cells:{role:"Collaborating artists"}},
            {id:"tm8", cells:{role:"Sound engineer (live)"}},
            {id:"tm9", cells:{role:"Label / distributor contact"}}
          ]},
        { type:"info", title:"Where to find each team member", body:[
          "Session musicians: live shows, referrals from artists you respect; AirGigs / SoundBetter for remote. Do one session before committing.",
          "Mixing engineer: find mixes you love, credit-search on Spotify for Artists; Lost Stories Academy alumni. Send a test track before paying for the full project.",
          "Collaborating artists: shows, Instagram DMs, open-mic scenes, who appears alongside you on playlists. Listen to 3+ of their songs, have a coffee first.",
          "Manager: they usually find you, be visible and professional with a clear trajectory. Check their roster: are you a priority or a portfolio filler?"
        ]},
        { type:"fill", id:"team_q", title:"", items:[
          {id:"tq_deleg", label:"The task that takes most of my time but could be delegated", long:true},
          {id:"tq_need", label:"What my career most needs right now (management / PR / booking / label)"},
          {id:"tq_before", label:"What I need in place before approaching a manager", long:true}
        ]},
        { type:"checklist", id:"team_actions", title:"Your action items", items:[
          {id:"te_deck", text:"Write a one-page artist deck (bio, best tracks, live history, metrics) for industry conversations"},
          {id:"te_mgr", hideFor:["dj","djprod"], text:"Identify 3 managers who work with artists at your stage, research their rosters"},
          {id:"te_admin", text:"List every weekly admin task, circle the one that drains the most music-making time"},
          {id:"te_system", text:"Set up 1 system that saves you 2+ hours/week (scheduling tool, template emails, asset folder)"}
        ]},
        { type:"note", id:"team_notes" }
      ]
    },

    /* 10 · ADVANCED REVENUE & POSITIONING -------------------------------- */
    {
      id: "advanced", name: "Advanced revenue & positioning", tag: "Sync, a contact pipeline, and a career that lasts.",
      plain: "This is how careers stop being random. Turn your contacts into a pipeline you work 15 minutes a day.",
      lesson:{ idea:"Careers stop being random when your contacts become a pipeline you work a little every day.", points:["Sort your network into warm advocates, warm potentials, referral nodes, cold targets and latent contacts. Warm converts 5 to 10 times better than cold.","Work it 15 minutes a day: follow up Monday, one warm reach Wednesday, one new pitch Friday.","Grow from chasing one-off gigs, to keeping a steady flow of conversations going, to income that keeps coming without chasing each one.","Build a sync catalogue: instrumental versions of your most placeable songs, ready when an opportunity lands."], example:{ k:"Real case: OAFF (Kabeer Kathpalia)", lead:"OAFF built his composing career the unglamorous way before any film called. He and his partner Savera spent years composing ad jingles, commissioned and commercial work, while releasing independent music on the side.", rows:[["Early income","Ad jingles, commissioned work"],["Debut single","2018, independent, with Savera"],["Breakthrough","2022, scored the film Gehraiyaan"],["Path","Years of smaller briefs before the big one"]], take:"The jingles and commissioned work were not a detour, they were the pipeline. Every small paid brief built the relationships and the reel that got him the big one. Non-commercial income compounds the same way warm contacts do.", src:"Publicly reported (The Better India and press)." } },
      deepen:{ read:[{label:"Sync licensing in India",href:"/guides/sync-licensing-music-ads-film-india/"}] },
      blocks: [
        { type:"table", id:"contact_audit", tools:[{kind:"template",label:"Contact directory template",href:"/toolkit/contact-directory-template/"},{kind:"template",label:"Competition analysis template",href:"/toolkit/competition-analysis-template/"}], title:"Contact audit: your network by category",
          help:"Sort real people into these buckets. Warm contacts convert 5–10x better than cold.",
          gloss:"'Warm' = people who already know you. 'Cold' = people you've never met. Always start with warm, they're far more likely to say yes.",
          columns:[
            {key:"cat", label:"Category", type:"readonly"},
            {key:"who", label:"Who belongs here (names)", type:"text"},
            {key:"ask", label:"What you can ask them for", type:"readonly"},
            {key:"when", label:"When to activate", type:"readonly"}
          ],
          rows:[
            {id:"na1", cells:{cat:"Warm advocates: people who've hired, booked or recommended you", ask:"Re-hire, referral, testimonial", when:"First, they already trust you"}},
            {id:"na2", cells:{cat:"Warm potentials, know your work, never hired you", ask:"An intro chat, not a pitch, ask what they're working on", when:"Second, reactivate before cold"}},
            {id:"na3", cells:{cat:"Referral nodes, connectors with wide networks", ask:"A specific intro, not 'keep me in mind'", when:"When you have something specific to pitch"}},
            {id:"na4", cells:{cat:"Cold targets: brands, venues or press you've never met", ask:"A compelling cold approach with social proof", when:"Last"}},
            {id:"na5", cells:{cat:"Latent contacts, silent 12+ months, remember you", ask:"A genuine reconnect, 'how's your project?' first", when:"Ongoing"}}
          ]},
        { type:"table", id:"pipeline_active", title:"Your current pipeline: active conversations",
          columns:[
            {key:"opp", label:"Contact / opportunity", type:"text"},
            {key:"stage", label:"Stage", type:"chips", options:["early","mid","close"]},
            {key:"needed", label:"What's needed to move forward", type:"text"},
            {key:"next", label:"Next action", type:"text"}
          ], rows:5 },
        { type:"table", id:"weekly_pipeline", title:"Weekly pipeline actions (15 min/day)",
          gloss:"In plain words: grow from chasing one-off gigs, to keeping a steady flow of conversations going, to income that keeps coming in without chasing each one.",
          columns:[
            {key:"day", label:"Day", type:"readonly"},
            {key:"act", label:"Action", type:"readonly"},
            {key:"done", label:"Done this week?", type:"check"}
          ],
          rows:[
            {id:"wp1", cells:{day:"Monday", act:"Follow up on outstanding proposals or unanswered pitches from last week"}},
            {id:"wp2", cells:{day:"Wednesday", act:"One warm outreach, reactivate a latent contact or check in with a warm potential"}},
            {id:"wp3", cells:{day:"Friday", act:"One new cold pitch, or one new connection (show, DM, LinkedIn)"}},
            {id:"wp4", cells:{day:"End of month", act:"Income audit + pipeline review: what closed? what stalled? what needs a new approach?"}}
          ]},
        { type:"fill", id:"adv_q", title:"", items:[
          {id:"adv_stage", label:"Where am I now: chasing one-off gigs, a steady flow of conversations, or income that keeps coming without chasing?"}
        ]},
        { type:"info", id:"sync_how", showIf:{any:[{f:"archetype",is:["noncommercial"]},{f:"sync_interest",is:["yes"]}]}, title:"Sync: how your music earns without you performing", body:[
          "Sync is your music licensed into a film, ad, series, game or branded video. For a non-commercial artist it is often the biggest earner, and it rewards a clean, ready catalogue over a big audience.",
          "What a supervisor needs: a track that fits the brief, an instrumental version, clean stems, and clear ownership (a signed split sheet so there is no dispute later).",
          "Where to pitch in India: music supervisors and ad agencies directly, sync libraries, and briefs that come through IPRS and festival networks. One placement can pay more than a year of streams.",
          "This isn't only a Hindi-film thing: Tamil, Telugu, Malayalam and Kannada cinema all license outside music regularly, often through the same composer's team or a regional music supervisor. If you work in a regional language, pitch regional-industry music directors and production houses directly, not just pan-India agencies."
        ]},
        { type:"table", id:"sync_catalogue", showIf:{any:[{f:"archetype",is:["noncommercial"]},{f:"sync_interest",is:["yes"]}]}, title:"Your sync catalogue",
          help:"List what is ready to pitch. The more Yes columns, the faster you can say yes to a brief.",
          columns:[
            {key:"track", label:"Track", type:"text"},
            {key:"mood", label:"Mood / tempo", type:"text"},
            {key:"inst", label:"Instrumental ready?", type:"chips", options:["Yes","No"]},
            {key:"stems", label:"Clean stems ready?", type:"chips", options:["Yes","No"]},
            {key:"cleared", label:"Rights cleared?", type:"chips", options:["Yes","Needs a split sheet"]},
            {key:"pitched", label:"Pitched to", type:"text"}
          ], rows:4 },
        { type:"checklist", id:"advanced_actions", title:"Your action items", items:[
          {id:"ad_audit", text:"Run the 10-minute contact audit: phone contacts + Instagram + email, sort into the 5 categories"},
          {id:"ad_warm", text:"Identify your 3 warmest advocates, reach out to one this week with a specific ask"},
          {id:"ad_inst", hideFor:["dj"], text:"Create instrumentals of your 5 most commercially viable tracks (for sync)"},
          {id:"ad_sync", hideFor:["dj"], text:"Research 3 sync licensing platforms or agents operating in India"},
          {id:"ad_5yr", text:"Map your 5-year milestones in concrete terms: releases, revenue, team"}
        ]},
        { type:"note", id:"advanced_notes" }
      ]
    },

    /* 11 · SUPPORT & LEVERAGE -------------------------------------------- */
    {
      id: "support", name: "Support & leverage", tag: "Grants, bodies and doors most artists never use.",
      plain: "There is free money, rights royalties and open doors out there that most independent artists never claim. This is where you find them.",
      deepen:{ read:[{label:"India music grants & funding guide",href:"/toolkit/india-music-grants-funding-guide/"},{label:"Music grants & residencies in India (Rolling Stone)",href:"https://rollingstoneindia.com/music-grants-residencies-india-indie-musicians/"}], news:true },
      lesson:{ idea:"You don't have to fund and fight for everything alone. Grants, rights bodies and open calls exist for exactly you, most artists just never apply.", points:[
        "Grants are non-dilutive: free money you don't pay back and don't give up any rights for. Indian and international ones fund releases, travel and collaborations.",
        "Rights bodies pay you for years: IPRS for the song, PPL for the recording, and ISAMRA (formerly ISRA) for you as the performer. Join every one that applies to you.",
        "Open calls, competitions and residencies are how unknown artists get discovered and funded. Applying is free.",
        "You grow faster inside a community than alone. Find your collective, your scene, and the people two steps ahead of you."
      ]},
      blocks: [
        { type:"table", id:"grants", title:"Grants & funding to apply for",
          gloss:"Non-dilutive means free money you keep all the rights to. Most take one application. Apply even if you think you won't get it.",
          columns:[{key:"g",label:"Grant / fund",type:"readonly"},{key:"what",label:"What it's for",type:"readonly"},{key:"status",label:"Will you apply?",type:"chips",options:["Applied","Shortlisted","To do","Not for me"]}],
          rows:[
            {id:"g1",cells:{g:"Serendipity Arts, Independent Music Production Grant",what:"Up to ₹1.5 lakh to make and release original music. Open to solo, band or collective."}},
            {id:"g2",cells:{g:"India Foundation for the Arts (IFA)",what:"Arts practice, research and collaboration grants, up to ₹3 lakh (varies by programme)."}},
            {id:"g3",cells:{g:"British Council programmes",what:"India-UK collaboration and exchange funding, when India is in the current round. Eligibility rotates, so check the live call."}},
            {id:"g4",cells:{g:"Goethe-Institut / Max Mueller Bhavan",what:"Indo-German collaboration, mobility and residency grants."}},
            {id:"g5",cells:{g:"Your state cultural body or an embassy cultural arm",what:"Local grants, showcase slots and travel support (Alliance Française, Japan Foundation, Pro Helvetia and more)."}}
          ] },
        { type:"table", id:"crowdfunding", title:"Funding a specific project (crowdfunding)",
          help:"Different from a grant: you're asking your own audience to back one release or video, usually with a reward (early access, a credit, merch).",
          gloss:"Heads up: Kickstarter requires the creator to be a resident of one of its ~26 eligible countries with a local bank account, India is not on that list, so it only works if a friend abroad co-runs it with you. Wishberry is built for India, but check it is still taking new campaigns before you plan around it.",
          columns:[{key:"r",label:"Route",type:"readonly"},{key:"what",label:"What it is",type:"readonly"},{key:"start",label:"Where to start",type:"readonly"}],
          rows:[
            {id:"cf1",cells:{r:"Wishberry",what:"India-based crowdfunding built for creative projects, has funded independent albums and music videos before",start:"wishberry.in: first check it is live and accepting campaigns, then read 3 funded music campaigns before you draft your own"}},
            {id:"cf2",cells:{r:"Direct fan ask",what:"A UPI link or 'support my next release' post to people who already follow you, zero platform fees, works at any audience size",start:"Pair with the [1,000 true fans approach](/guides/build-fanbase-1000-true-fans-india/), ask the 10 people who already comment on everything"}},
            {id:"cf3",cells:{r:"Kickstarter / Indiegogo",what:"Bigger reach, but Kickstarter needs a creator resident in an eligible country (not India) with a local bank account",start:"Only realistic with a co-creator based abroad, check current eligibility before planning around it"}}
          ] },
        { type:"checklist", id:"bodies", title:"Rights bodies & unions to join",
          gloss:"Each one pays you a different royalty. Joining is one-time and then pays you for years.",
          items:[
            {id:"b_iprs",text:"IPRS, for the composition and lyrics if you write (iprs.org)"},
            {id:"b_ppl",text:"PPL India, for the sound recording you own (pplindia.org)"},
            {id:"b_isra",text:"ISAMRA (formerly ISRA), for you as the singer or session performer, the Section 38A performer royalty (isamracopyright.com)"},
            {id:"b_find",text:"Find any association for your scene (film music, folk, classical, regional) and see what support it offers"}
          ] },
        { type:"table", id:"opencalls", title:"Open calls, competitions & residencies",
          gloss:"Where unknown artists get discovered and funded. Applying is free. Track a few and apply on repeat.",
          columns:[{key:"o",label:"Opportunity",type:"text"},{key:"type",label:"Type",type:"chips",options:["Grant","Competition","Residency","Festival call","Label call"]},{key:"deadline",label:"Deadline",type:"text"},{key:"applied",label:"Applied?",type:"chips",options:["Yes","No"]}],
          rows:4 },
        { type:"qa", id:"community", title:"Your community & collective",
          gloss:"You grow faster with peers than alone. This maps the people and scene around you.",
          items:[
            {id:"cm_scene",q:"Who are 5 artists at your stage, in your city or genre, you could actually build with?"},
            {id:"cm_collective",q:"Is there a collective, label camp or online community you could join or start? Which one, and what's the first step?"},
            {id:"cm_ahead",q:"Who is 2 steps ahead of you that you could learn from, and how will you reach them this month?"}
          ]},
        { type:"checklist", id:"support_actions", title:"Your action items", items:[
          {id:"sa_grants",text:"Shortlist 3 grants or open calls you're eligible for and note their deadlines"},
          {id:"sa_apply",text:"Apply to at least 1 this month, even if you think it's a long shot"},
          {id:"sa_bodies",text:"Join every rights body that applies to you (IPRS, PPL, ISAMRA)"},
          {id:"sa_community",text:"Reach out to 2 artists at your stage and 1 who is ahead of you"},
          {id:"sa_fund",text:"If a specific release or video needs money, pick one funding route from the table above and name the first step"}
        ]},
        { type:"note", id:"support_notes" }
      ]
    },

    /* 12 · 90-DAY PLAN ---------------------------------------------------- */
    {
      id: "plan", name: "Your 90-day plan", tag: "What you've built, and exactly what comes next.",
      plain: "This is the payoff. A concrete 3-month plan with verifiable milestones. Tick these off in real life over the next 90 days.",
      lesson:{ idea:"A plan you can't verify is just a wish. This turns everything above into 90 days of concrete moves.", points:["Month 1 is foundation: identity, recording setup and rights. Month 2 is build: release, distribution, social. Month 3 is revenue: first income streams.","Every milestone is checkable: a confirmation email, a booking, 50 subscribers, not a vibe.","Pick one accountability partner and a single most-important focus. Focus beats a long to-do list.","Re-rate your 8 pillars against week one. Seeing the movement is the proof it worked."] },
      deepen:{ read:[{label:"12-week release plan",href:"/guides/12-week-release-plan-india/"}], news:true },
      blocks: [
        { type:"checklist", id:"m1_identity", title:"Month 1 · Foundation · Weeks 1–2: Identity", items:[
          {id:"m1a", text:"Complete the identity sentence, share with 3 people outside music for feedback", showIf:{f:"ladder_now",not:["4","5"]}},
          {id:"m1b", text:"Answer the 3 territory questions, a paragraph each", showIf:{f:"ladder_now",not:["4","5"]}},
          {id:"m1c", text:"Audit your last 9 Instagram posts, do they look like one artist?", showIf:{f:"ladder_now",not:["4","5"]}},
          {id:"m1d", hideFor:["dj"], text:"Listen to 3 tracks back-to-back, sonic identity test", showIf:{f:"ladder_now",not:["4","5"]}},
          {id:"m1e", text:"Define your specific listener in one sentence", showIf:{f:"ladder_now",not:["4","5"]}},
          {id:"m1f", text:"Write a new bio using the identity sentence as the opening line", showIf:{f:"ladder_now",not:["4","5"]}},
          {id:"m1adv", text:"You're further along the ladder: review your identity sentence and bio against what's actually working live and on socials right now. Still sharp? Move straight to weeks 3-4. If not, revisit the Identity section properly rather than rebuilding from scratch here.", showIf:{f:"ladder_now",is:["4","5"]}}
        ]},
        { type:"fill", id:"between_releases", showIf:{f:"craft",is:["djprod"]}, title:"Between releases: your next 8 weeks", help:"No release date yet? Then this is your season of making and testing. Pick dates, even rough ones, so the plan has a spine.", items:[
          {id:"br_date", label:"Your next release date (pick one, 8+ weeks out, you can move it)"},
          {id:"br_track", label:"Which track, and why this one (what the floor or your listeners told you)", long:true},
          {id:"br_weekly", label:"Your weekly rhythm while making it (e.g. 'test a demo in Saturday's set, post 1 studio clip on Wednesday')", long:true},
          {id:"br_launch", label:"Launch countdown start date (6 weeks before release: lock artwork, pitch, plan your clips)"}
        ]},
        { type:"checklist", id:"m1_setup", title:"Month 1 · Weeks 3–4: Production setup + Rights", items:[
          {id:"m1g", hideFor:["dj"], text:"Audit your recording setup: mic, interface, headphones, room. List what's missing.", showIf:{f:"gear",not:["studio","producer"]}},
          {id:"m1h", hideFor:["dj"], text:"Only if it is clearly holding you back: buy one missing basic (headphones or a mic) under ₹15,000. Otherwise put the money into one good mix.", showIf:[{f:"budget",is:["small","real"]},{f:"release_stage",not:["burnt"]},{f:"gear",not:["studio","producer"]}]},
          {id:"m1h0", hideFor:["dj"], text:"No gear budget? Your phone is enough to start. Spend nothing on gear, put any money into one good mix instead.", showIf:{any:[{f:"budget",is:["none"]},{f:"release_stage",is:["burnt"]}]}},
          {id:"m1i", hideFor:["dj"], text:"Record one demo, then hang a blanket or duvet behind you to soften echo and record again. Hear the difference.", showIf:{f:"gear",is:["phone","home"]}},
          {id:"m1i2", hideFor:["dj"], text:"You have the gear, so the bottleneck is shipping. Nail the first 15 seconds and a clean master, then move to the next song.", showIf:{f:"gear",is:["studio","producer"]}},
          {id:"m1j", hideFor:["dj"], text:"Get one song mixed: message 2 or 3 engineers (SoundBetter, or a local or student engineer) and compare quotes.", showIf:[{f:"budget",is:["small","real"]},{f:"release_stage",not:["burnt"]}]},
          {id:"m1j0", hideFor:["dj"], text:"No budget for a mix? Trade a mix with a producer friend, or learn a basic mix free on YouTube and master free on BandLab.", showIf:{any:[{f:"budget",is:["none"]},{f:"release_stage",is:["burnt"]}]}},
          {id:"m1dj1", showIf:[{f:"craft",is:["dj","djprod"]},{f:"dj_booked",not:["sometimes","regular"]}], text:"Set up your library: free DJ software, every track you play bought and tagged with BPM and key"},
          {id:"m1dj2", showIf:[{f:"craft",is:["dj","djprod"]},{f:"dj_booked",not:["sometimes","regular"]}], text:"Practise 3 times a week and record every session"},
          {id:"m1djb", showIf:[{f:"craft",is:["dj","djprod"]},{f:"dj_booked",is:["sometimes","regular"]}], text:"Prune your library and tag every new track with BPM, key and energy"},
          {id:"m1dj3", showIf:{f:"craft",is:["dj","djprod"]}, text:"Milestone: one promoter-ready 60-minute mix recorded, plus a 20-minute best-of"},
          {id:"m1dj4", showIf:[{f:"craft",is:["dj","djprod"]},{f:"dj_gear",not:["club"]},{f:"dj_booked",not:["sometimes","regular"]}], text:"Get at least one practice session on club CDJs or XDJs"},
          {id:"m1djr", showIf:{f:"craft",is:["dj"]}, text:"Rights check: never sell or monetise a mix of other people's music, keep full mixes on Mixcloud, and keep your YouTube copyright strikes at zero"},
          {id:"m1k0", hideFor:["dj"], text:"No releases yet? Keep split sheets and credits from day one; register with IPRS and PPL once your first song is live.", showIf:{f:"release_stage",is:["nothing"]}},
          {id:"m1k", hideFor:["dj"], text:"iprs.org, start membership and gather documents (the one-time joining fee is money you earn back).", showIf:{f:"release_stage",not:["nothing"]}},
          {id:"m1l", hideFor:["dj"], text:"pplindia.org: check how to register your recordings, or confirm your distributor does it for you.", showIf:{f:"release_stage",not:["nothing"]}},
          {id:"m1m", hideFor:["dj"], text:"Distributor dashboard, confirm Content ID active", showIf:{f:"release_stage",not:["nothing"]}},
          {id:"m1n", hideFor:["dj"], text:"Verify composer/lyricist credits on all existing releases", showIf:{f:"release_stage",not:["nothing"]}},
          {id:"m1band", text:"Write and sign a split sheet with your bandmates now, before anything else releases, who owns what and the % of each", showIf:{f:"act_type",is:["band","collective"]}}
        ]},
        { type:"checklist", id:"m2", title:"Month 2 · Build · Release, distribution, social", items:[
          {id:"m2a", hideFor:["dj"], text:"Choose your distributor: {distributor}.", showIf:{f:"release_stage",not:["few","lots"]}},
          {id:"m2b", hideFor:["dj"], text:"Set up the distributor with the correct royalty recipient details"},
          {id:"m2c", hideFor:["dj","djprod"], text:"Plan your next release, a single, 4–6 weeks from today"},
          {id:"m2d", hideFor:["dj"], text:"Complete the pre-release metadata checklist for the single"},
          {id:"m2e", hideFor:["dj"], text:"Submit your Spotify editorial pitch 7+ days before release"},
          {id:"m2f", hideFor:["dj"], text:"Create 3–5 Reels or Shorts from the track's 15–30s hook", showIf:{f:"archetype",not:["noncommercial"]}},
          {id:"m2dj1", showIf:{f:"craft",is:["dj","djprod"]}, text:"Mixcloud profile live, your best mix uploaded with the tracklist"},
          {id:"m2dj2", showIf:{f:"craft",is:["dj","djprod"]}, text:"DJ press kit done: mixes, set video, sound + BPM line, photos, tech rider, fee range"},
          {id:"m2dj3", showIf:{f:"craft",is:["dj","djprod"]}, text:"Go to 4 nights in your city that play your sound and meet the people running them"},
          {id:"m2dj4", showIf:{f:"craft",is:["dj","djprod"]}, text:"Post 2 crowd or transition clips a week, tagging the venue and promoter"},
          {id:"m2dj5", showIf:{f:"craft",is:["djprod"]}, text:"Test your next own track in 3 sets, release it, and send it as a promo to 10 DJs 2 weeks before"},
          {id:"m2mx1", showIf:{f:"craft",is:["djprod"]}, text:"Put your own track in your next mix, timestamped, with a pinned comment linking to it"},
          {id:"m2mx2", showIf:{f:"craft",is:["djprod"]}, text:"Ask your distributor whether you can get an Official Artist Channel"},
          {id:"m2mx3", showIf:{f:"craft",is:["dj","djprod"]}, text:"A WhatsApp Channel or email link in the first line of every mix description"},
          {id:"m2dj6", showIf:{f:"craft",is:["dj","djprod"]}, text:"Milestone: one guest mix pitched to an online radio show or mix series"},
          {id:"m2g", hideFor:["dj"], text:"Write a short press note and send it to 3 outlets or curators who cover your genre"},
          {id:"m2h", hideFor:["dj"], text:"Milestone: 1 track submitted to Spotify editorial (confirmation email received)"},
          {id:"m2i", hideFor:["dj"], text:"Milestone: distributor confirmed and active (login + payment saved)"},
          {id:"m2j", text:"Milestone: a 4-week content calendar created (dates, topics, platform)", showIf:{f:"archetype",not:["noncommercial"]}},
          {id:"m2k", text:"Milestone: email list or WhatsApp Channel exists (even 0 subscribers, the pipe is in place)"},
          {id:"m2l", hideFor:["dj"], text:"Milestone: IPRS application submitted (reference number received)", showIf:{f:"release_stage",not:["nothing"]}}
        ]},
        { type:"checklist", id:"m3", title:"Month 3 · Revenue · First income streams", items:[
          {id:"m3dj1", showIf:[{f:"craft",is:["dj","djprod"]},{f:"dj_booked",not:["sometimes","regular"]}], text:"Pitch 5 promoters for opening slots, with your 20-minute best-of and the exact slot you want"},
          {id:"m3dj2", showIf:{f:"craft",is:["dj","djprod"]}, text:"Write down your minimum fee for a club set and for a private event"},
          {id:"m3dj3", showIf:{f:"craft",is:["dj","djprod"]}, text:"Decide on the private-event lane (weddings, corporate): yes, no, or under a separate name"},
          {id:"m3dj4", showIf:{f:"craft",is:["dj","djprod"]}, text:"After every gig, thank the promoter within 48 hours and ask about the next date"},
          {id:"m3or1", showIf:{f:"craft",is:["djprod"]}, text:"Play 2 or 3 of your own tracks in every DJ set, and film the room when they land"},
          {id:"m3or2", showIf:{f:"craft",is:["djprod"]}, text:"Rehearse a 20 to 30 minute hybrid set (live guitar, vocals or another instrument over your own tracks)"},
          {id:"m3or3", showIf:{f:"craft",is:["djprod"]}, text:"Target: 1 booking for your hybrid or original set, not just a DJ slot"},
          {id:"m3dj5", showIf:[{f:"craft",is:["dj","djprod"]},{f:"dj_booked",not:["sometimes","regular"]}], text:"Target: 2 bookings, at least one of them paid"},
          {id:"m3djb1", showIf:[{f:"craft",is:["dj","djprod"]},{f:"dj_booked",is:["sometimes","regular"]}], text:"Ask a promoter who already books you about a residency or a better slot"},
          {id:"m3djb2", showIf:[{f:"craft",is:["dj","djprod"]},{f:"dj_booked",is:["sometimes","regular"]}], text:"Raise your fee for new promoters by one step, and write the new number down"},
          {id:"m3a", hideFor:["dj"], text:"Research 10 venues in your city that book indie artists", showIf:{f:"archetype",not:["noncommercial","creator"]}},
          {id:"m3b", hideFor:["dj","djprod"], text:"Build an artist pitch pack: EPK with bio, photos, links, 2–3 demos"},
          {id:"m3c", hideFor:["dj","djprod"], text:"Send 5 booking enquiries this month", showIf:{f:"archetype",not:["noncommercial","creator"]}},
          {id:"m3d", text:"Apply to 2 college cultural committee mailing lists for fest season", showIf:{f:"archetype",not:["noncommercial","creator"]}},
          {id:"m3e", hideFor:["dj"], text:"Build a media kit: 1 page with audience numbers, engagement and a rate card", showIf:{f:"archetype",is:["commercial","creator","mixed"]}},
          {id:"m3f", text:"Identify 3 brands whose audience overlaps yours and find their marketing leads", showIf:{f:"archetype",is:["commercial","creator","mixed"]}},
          {id:"m3g", text:"Offer one product-for-content collaboration to a brand in your niche", showIf:{f:"archetype",is:["commercial","creator","mixed"]}},
          {id:"m3nc1", text:"List 5 films, ad agencies or music supervisors to pitch your catalogue to for sync", showIf:{f:"archetype",is:["noncommercial"]}},
          {id:"m3nc2", text:"Prepare instrumental versions and clean stems of your 3 most placeable songs", showIf:{f:"archetype",is:["noncommercial"]}},
          {id:"m3nc3", text:"Set a teaching or session rate and post one 'taking students / open for sessions' note", showIf:{f:"archetype",is:["noncommercial"]}},
          {id:"m3h", text:"Post one 'available for lessons' Story, test demand", showIf:{f:"archetype",not:["noncommercial"]}},
          {id:"m3i", hideFor:["dj","djprod"], text:"Target: 1 live booking, even unpaid (prove you can deliver a set)", showIf:{f:"archetype",not:["noncommercial","creator"]}},
          {id:"m3dp", text:"Target: 1 booking for your originals or a hybrid set (not just a DJ slot), even a short one", showIf:{f:"craft",is:["djprod"]}},
          {id:"m3cr1", text:"Target: 1 piece of content that outperforms your usual average, double down on what it did right", showIf:{f:"archetype",is:["creator"]}},
          {id:"m3j", hideFor:["dj"], text:"Target: 1 real pitch sent to a decision-maker (a brand, or a sync or music supervisor) with your kit"},
          {id:"m3k", text:"Target: 50 email or WhatsApp Channel subscribers"},
          {id:"m3l", hideFor:["dj"], text:"Target: 1 release live with correct metadata, Content ID active, IPRS confirmed", showIf:{f:"release_stage",not:["nothing"]}},
          {id:"m3band", text:"Agree the gig-fee split and who collects/holds the money before your next show, in writing", showIf:{f:"act_type",is:["band","collective"]}}
        ]},
        { type:"pillars", id:"review", title:"Baseline vs now: where you've moved", mode:"review",
          help:"Re-rate each pillar. Seeing the movement is the whole point." },
        { type:"fill", id:"plan_close", title:"", items:[
          {id:"focus90", label:"My single most important focus for the next 90 days", long:true},
          {id:"partner90", label:"My accountability partner for the next 90 days (a friend, another artist, anyone who'll check on you)"}
        ]},
        { type:"checklist", id:"plan_actions", title:"Your action items", items:[
          {id:"pl_work", text:"Work through the 3-month checklists above, mark what's already done"},
          {id:"pl_partner", text:"Choose 1 accountability partner and schedule a 90-day check-in"},
          {id:"pl_share", text:"Share your 90-day plan with someone who'll hold you to it"},
          {id:"pl_reread", text:"Re-read your identity sentence, has it changed?"}
        ]},
        { type:"note", id:"plan_notes" }
      ]
    },

    /* 12 · RESOURCES ------------------------------------------------------ */
    {
      id: "resources", name: "Resources", tag: "The tools and contacts you'll keep coming back to.",
      plain: "Bookmark this. Fill in your own account links as you set each one up.",
      lesson:{ idea:"Keep this shelf close. The tools and contacts here are the ones you'll come back to for years.", points:["Fill in your own account links as you set each one up, so your whole setup lives in one place.","Our reviewer list, venue pages, radar and royalty calculator do a lot of the legwork for free.","Log every industry contact you make. Future-you will thank present-you."] },
      blocks: [
        { type:"table", id:"tools", title:"Key platforms and tools",
          columns:[
            {key:"tool", label:"Platform / tool", type:"readonly"},
            {key:"purpose", label:"Purpose", type:"readonly"},
            {key:"link", label:"Your account / link", type:"text"}
          ],
          rows:[
            {id:"to1", cells:{tool:"IPRS · iprs.org", purpose:"Register compositions, collect performance royalties"}},
            {id:"to2", cells:{tool:"PPL India · pplindia.org", purpose:"Register masters, collect neighbouring rights"}},
            {id:"to3", cells:{tool:"RouteNote (free), DistroKid / Madverse (paid)", purpose:"Distribution to all DSPs"}},
            {id:"to4", cells:{tool:"Spotify for Artists", purpose:"Pitch to editorial, view analytics"}},
            {id:"to5", cells:{tool:"JioSaavn ArtistOne", purpose:"Pitch to JioSaavn editorial"}},
            {id:"to5b", cells:{tool:"Amazon Music for Artists", purpose:"Pitch to Amazon editorial, claim your profile"}},
            {id:"to5c", cells:{tool:"YouTube for Artists / Studio", purpose:"Claim your official artist channel, see analytics"}},
            {id:"to6", cells:{tool:"Mailchimp / Kit (formerly ConvertKit)", purpose:"Email list, your owned audience"}},
            {id:"to7", cells:{tool:"songsplits.com", purpose:"Free split-sheet template for collaborations"}},
            {id:"to8", cells:{tool:"SoundBetter / AirGigs", purpose:"Find remote session musicians and engineers"}},
            {id:"to9", cells:{tool:"India Indie Music Radar", purpose:"[1,100+ curators & reviewers](/reviewers/) and [the artist radar](/radar.html)"}},
            {id:"to10", cells:{tool:"Venues & live shows", purpose:"[Venues by city](/venues/) and [upcoming shows](/live/)"}},
            {id:"to11", cells:{tool:"The toolkit & royalty calculator", purpose:"[Guides & templates](/toolkit/) and the [royalty calculator](/tools/royalty-calculator/)"}}
          ]},
        { type:"table", id:"press", title:"Media and press contacts",
          help:"Tip: our [reviewer list](/reviewers/) already has 1,100+ curators with submission info.",
          columns:[
            {key:"pub", label:"Publication", type:"readonly"},
            {key:"link", label:"Submission link / email", type:"text"},
            {key:"resp", label:"Response time", type:"text"},
            {key:"last", label:"Last submitted", type:"text"}
          ],
          rows:[
            {id:"pr1", cells:{pub:"Rolling Stone India"}},
            {id:"pr2", cells:{pub:"Wild City"}},
            {id:"pr3", cells:{pub:"Indian Music Diaries"}},
            {id:"pr4", cells:{pub:"Homegrown"}}
          ]},
        { type:"table", id:"industry_contacts", title:"Industry contacts you make",
          columns:[
            {key:"name", label:"Name", type:"text"},
            {key:"role", label:"Role / company", type:"text"},
            {key:"met", label:"How you met", type:"text"},
            {key:"contact", label:"Email / contact", type:"text"},
            {key:"status", label:"Follow-up", type:"text"}
          ], rows:6 },
        { type:"checklist", id:"resources_actions", title:"Your action items", items:[
          {id:"rs_links", text:"Fill in your current account links for each platform above"},
          {id:"rs_radar", text:"Use the [reviewer list](/reviewers/) to find 10 free press curators to pitch"},
          {id:"rs_log", text:"Log every industry contact you make in the table above"}
        ]},
        { type:"note", id:"resources_notes" }
      ]
    }
  ]
};
