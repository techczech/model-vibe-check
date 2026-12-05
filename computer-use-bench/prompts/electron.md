JOB: inspect a desktop app (ReportScout, an Electron app) that is ALREADY RUNNING with a Chrome DevTools endpoint at {CDP}.
Connect with `chromium.connectOverCDP("{CDP}")` from playwright-core (do NOT launch the app, do NOT launch a browser for this job) and list `browser.contexts().flatMap(c => c.pages())`. The app has several pages (including report previews); the main window is the page whose title is "ReportScout". Use that one.
Rules: read-only. The only click allowed is the Gallery toggle described below. When done, disconnect (`browser.close()` on a CDP connection only disconnects); never quit the app.
1. Save a screenshot of the window as screenshot-1-list.png.
2. Read these facts from the UI (use exactly the visible text):
   - "search_box_placeholder": the placeholder text of the main search box
   - "view_toggle_options": list of the labels of the two-option view toggle
   - "initial_view": which of those options is selected right now
   - "action_buttons": list of the labels of the three action buttons for the selected report (the ones that open, reveal and copy it)
   - "search_in_options": list of the labels of the "Search in" choices
3. Click the Gallery option of the view toggle. Wait about 2 seconds. Save screenshot-2-gallery.png.
4. Add "view_after_click": which toggle option is selected now.
5. Put your observations about anything visibly wrong in `defects` using a short CSS-like description of the element as "element" (empty list if nothing looks wrong).
Finally click the List option again to restore the view.
