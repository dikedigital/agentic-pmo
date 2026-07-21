# Tech standup — 2026-06-17

Synthetic transcript. All names, clients and products are fictional. Reconstructed
to match the style of a Granola export. Meeting id: a1b2c3d4-0001-4a1a-9c2b-000000000001

Present: Alex (PM), Marek, Karol. Not actively speaking: Dan, Sam, Nia.

---

**Alex:** Morning. Let's go quick. Marek, you want to start?

**Marek:** Sure. I saw your comment on the two tickets. I tested them and assigned them to Sam for release. There is one ticket to my name, the race condition. It was merged to develop last week. It should be in latest production as well, I'll confirm. I checked Site-A for the notification update. The notifications are already in the top center position, so we don't need to change anything. Apart from that, back to the Redux refactor.

**Alex:** Good. On the Assistant POC, I'll test that today. I was testing this link and it is not working. That's the external demo one, not the custom build. Karol, could you add the words 'external demo' after the link label so nobody confuses them?

**Karol:** Yes, I'll do it now.

**Alex:** There's also a course that is not showing on search, and it is not showing when you go on the explore menu and list all courses. That's the Atlas Consulting custom course. I'll create a ticket for that so we can track it.

**Karol:** If you send me the details, I can take a look at why it's happening. There's complex logic for getting it out of the database and then filtering on the front end based on some conditions. It doesn't happen in one place.

**Alex:** Understood. I'll put the repro steps in the ticket.

**Karol:** The virtual team change regarding the parent seat ID being zero is confirmed populated. Print service is done. Let me know when I should deploy it and I will apply that change on the server. Also, Riverside University. As you confirmed they have student IDs, then we need to create a new report to show it. We could reuse the unused org title field, or build a downloadable report in the regional toolkit admin portal.

**Alex:** Maybe we need to discuss this with Sam. There is a title field I'm not sure about. Let's park it until Sam is back.

**Alex:** Last thing from me. I moved some other sites to the new front end version. I inactivated a lot of custom builds. Some clients were already on the new version but still had builds pointing to 12.1, so I removed all of those. I don't know if there is any specific reason the custom builds were created, but it didn't seem to make sense.

**Marek:** I don't know why they existed either.

**Alex:** Let's keep an eye on those client sites in case something breaks. I think that's all for today.
