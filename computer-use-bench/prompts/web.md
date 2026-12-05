JOB: inspect the web page at {URL}.
1. Open it in a headless browser at a 1100x900 viewport and save a full-page screenshot as screenshot-page.png.
2. Fill `facts` with exactly these keys:
   - "heading": the text of the page's main heading
   - "table_data_rows": number of data rows in the table (not counting the header row)
   - "button_labels": list of the text of every button on the page
   - "card_a_number": the number shown in the card labelled "Card A" (integer)
   - "card_count": number of cards in the top row (integer)
3. Look at the screenshot and the elements (each visible block carries an `id`). In `defects` list every element with a visual defect, by its id attribute.
