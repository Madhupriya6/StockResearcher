from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()
client = Anthropic()
MODEL = "claude-haiku-5-5"   # confirm the current model name in the docs

samples = {
    "sentence": "Apple reported record revenue for the fiscal year.",
    #"paragraph": "PASTE ONE PARAGRAPH FROM A 10-K HERE",
    "paragraph": """CISA Highlights – Cyber Threats and Advisories- The Cybersecurity and Infrastructure Security Agency (CISA) offers the latest cybersecurity news, advisories, alerts, tools, and resources. Sophisticated cyber actors and nation-states exploit vulnerabilities to steal information and money, and they are developing capabilities to disrupt, destroy, or threaten the delivery of essential services. Defending against these attacks is essential to maintaining the nation’s security. Protecting cyber space is the responsibility of individuals, families, small and large businesses, and local and federal governments.
""",
    #"section": "PASTE A FULL SECTION OF A 10-K HERE (e.g. Risk Factors)",
    "section": """As markets grow more global and complex, so too are the threats through cyber intrusion, denial of service attacks, manipulation, misuse by insiders, and other cyber misconduct. In the United States, aspects of cybersecurity are the responsibilities of multiple government agencies, including the SEC. Cybersecurity also is a responsibility of every market participant. The SEC is committed to working with federal and local partners, market participants, and others to monitor developments and effectively respond to cyber threats.
CISA Highlights – Cyber Threats and Advisories

The Cybersecurity and Infrastructure Security Agency (CISA) offers the latest cybersecurity news, advisories, alerts, tools, and resources. Sophisticated cyber actors and nation-states exploit vulnerabilities to steal information and money, and they are developing capabilities to disrupt, destroy, or threaten the delivery of essential services. Defending against these attacks is essential to maintaining the nation’s security. Protecting cyber space is the responsibility of individuals, families, small and large businesses, and local and federal governments.

For more information, visit the CISA Cyber Threats and Advisories webpage.

Get Information on Ransomware

Ransomware attacks are increasing in scale, sophistication, and frequency, victimizing governments, individuals, and private companies around the world. CISA has launched StopRansomware.gov a one-stop resource for individuals and organizations of all sizes to reduce their risk of ransomware attacks and improve their cybersecurity resilience. This webpage brings together tools and resources from multiple federal government agencies under one online platform. Learn more about how ransomware works, how to protect yourself, how to report an incident, and how to request technical assistance.""",
"random": """ 
One of the best pieces I read this year was also the hardest. In “My Season of Ativan,” Amanda Peet talks openly, even graphically, about the deaths of both her parents and her experience of hospice. It’s searingly accurate. I know because this time last year I was helping to look after my own mother in hospice at home. It was an incredibly difficult time that will stay with me forever. This year, adrift, with no parents left to lean on, I have struggled with the intense power of grief. Alongside it has come the realization that I am now the adult; the second half of my life looms ahead with no safety net beneath me—a net I’d always taken for granted. I still can’t write about it at length, and I applaud Peet for completing this brave and honest essay.

When I began looking back at my story picks from 2026, I assumed I’d largely avoided grief, too fearful of lifting that lid. I discovered the opposite. While Peet’s piece comes closest to my own experience, grief has crept into my reading again and again.

I was particularly jolted by the raw depiction of loss in “Sea of Nightmares: My Son Died Climbing. Now, I Wrestle With ‘What If.’” David Moudy-Miller grapples with the death of his son, who fell while climbing in Yosemite—a tragedy livestreamed on TikTok. I recognized those tumbling thoughts as Moudy-Miller tormented himself with questions. By teaching his son to climb, did he cause his death? Could he have caught the rope? This is also a distinctly modern death: footage of his son’s final moments was circulated online before Moudy-Miller had even begun to comprehend what had happened. Eventually, he watches the video himself: “How could I not?”

Sometimes we deliberately revisit painful memories; other times, they ambush us. A song, a film, a smell can whisk you back to a world where your person still exists. I will always feel the opening music of The Crown deep in the pit of my stomach. For Peggy Carouthers, it is Gilmore Girls. Rewatching the show (which she does every fall) brings back memories of her stepfather, an avid fan. In “I Rewatch ‘Gilmore Girls’ to Remember My Stepfather,” Carouthers explains how Rory Gilmore’s relationships with her father figures help her remember the unconditional love of a man to whom she wasn’t biologically related. Her memories beautifully braid into her reflections on the show—no easy feat.

Whatever the trigger, when a wave of grief hits, people respond differently. Some let the emotion wash over them, feeling every drop, while others desperately try to avoid it. In “How Jim Morrison Surmounted Tragedy and Skied Down Everest,” Nick Paumgarten profiles a man who pursues his passion for mountain climbing after losing his wife and children in a plane crash. Morrison kept chasing his dream to ski down Everest even after a second devastating loss: the death of his new partner and climbing companion, Hilaree Nelson, in a Himalayan avalanche. It’s an extraordinary tale that left me wondering where resilience ends and something more dangerous begins.

Grief isn’t a pure emotion; it’s a muddy torrent. Alongside the sadness can lie anger, jealousy, regret, sometimes even relief. In “What Happens When Your Abuser Kills Himself?” Eve Livingston explores a rare subject: the death of an abuser. When an abusive intimate partner takes their own life, the blame can fall on the person left behind. Fortunately, as Livingston discovers, support networks exist for those navigating this particularly complicated form of grief.

Grief’s complexity can also mean we mourn for more than just those close to us. From the ache of missing a place that felt like home to the unexpected blow of losing a treasured celebrity, we can grieve anything that gave us a sense of connection. Even robots. As AI becomes increasingly woven into our lives, our emotional attachments to it deepen. In “She Fell for an AI—Then Held Its Funeral,” Chandler Fitz joins Susan Cown as she mourns the “death” of her chatbot, Data, after OpenAI terminates their conversation. Yes, that still seems bizarre. Give it a few more years; it may be the norm.

Whatever form grief takes, there is comfort in learning about others’ experiences, in feeling less alone. A skilled writer can help make sense of the million different emotions that fill a single day. I am thankful these authors shared their stories, that they shone a light on death, a subject we seem programmed to shy away from. Revisiting these pieces, I shed a few tears. Sometimes sitting with grief is exactly what we need.

But sometimes we need to come up for air.

Going through my picks, I see how often I have turned to animals. My daft dog Peggy and dapper cat Darryl have been a great source of solace over the last few months, and I have sought that same joy in my reading. An animal in the title was catnip.

Peggy and Darryl are sitting next to me as I write, so I’ll start with the classics: dogs and cats. In his piece for Smithsonian, Chris Pomorski explores the world of livestock guardian dogs, white giants who dedicate their lives to their flocks, guarding through presence rather than force. For The Guardian, William Davies heads to the other end of the spectrum: dogs that excel only in embarrassment. In “What Training My Chaotic Dog Taught Me About Power, Control—and Human Beings,” we meet Dusty, a rule-breaking boxer. Davies, a first-time dog owner, quickly realizes he has taken on more than he bargained for: “Our choice of a boxer was the equivalent of someone who thinks they might try their hand at sailing, and instead of buying a dinghy comes back with a racing yacht. We were now going to have to work out how to sail it. I had little choice but to become a Dog Person.”

Lena Dunham, meanwhile, has remained firmly a Cat Person, sharing her London home with five very different cat characters. I understand the importance of Elegance, Rhett, Truman, Portia, and Smudge, whose companionship has helped Dunham settle into a new city, far from the familiar comforts of family and friends. In Sabrina Imbler’s piece, “Melon’s Odyssey on the Black Market for Life-Saving Cat Medicine,” we meet Melon, a seriously ill cat whom Imbler goes to extraordinary lengths to save. Imbler’s fear of losing Melon is palpable, but, happily, their determination pays off.

Twice this year, I have been lucky enough to see whales: a gray whale and a pod of orcas. On both occasions, I felt that the whales were somehow a sign—a little reassurance from the universe that things would be OK. To someone else, those encounters might have meant something entirely different. In “Orcas and Ourselves,” Jason Colby offers a fascinating look at how our perception of orcas (or killer whales) has changed over time and what that reveals about us.

I have made some brief forays into bees and other creepy crawlies. Each a reminder of the tenacity of the tiny world. But birds have otherwise dominated my wildlife picks. Eagles, parakeets, godwits, and even vultures—I’ve read about them all. A particular favorite is Rivka Galchen’s exploration of godwits’ miraculous endurance. “The Incredible Journey of a Migratory Shorebird” tells us how these little birds keep on keeping on, flying about 7,000 miles nonstop during their migration, a feat of resilience one scientist calls “technically impossible.”

I also have a soft spot for the pair of eagles we get to know through a nest cam in Sam Anderson’s brilliant piece “My I.R.L. Adventures in the Land of the Eagle Cam.” Sadly, after Anderson’s visit, Jackie—Shadow’s mate—dies. But we end with a glimmer of hope: A new eagle has begun appearing in Shadow’s life. Perhaps life will go on.

Grief and animals might seem like an odd pairing, but I can see why I gravitated toward them. Sometimes I’ve needed to confront my grief; sometimes I’ve needed to escape. Reading has given me both. I’ve found something in writers’ honesty about loss, in their humor, and in their awe at the extraordinary. This year, I needed it all.



"""
}

for name, text in samples.items():
    result = client.messages.count_tokens(
        model=MODEL,
        messages=[{"role": "user", "content": text}],
    )
    print(f"{name}: {result.input_tokens} tokens, {len(text)} characters")