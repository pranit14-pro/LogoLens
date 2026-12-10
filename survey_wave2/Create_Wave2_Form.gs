/**
 * Logo Check! - wave 2 survey form (IIMA Project Course, logo positioning study)
 * Before running: upload L01.png ... L24.png (folder drive_upload/) to a Google Drive
 * folder named "logo_wave2_images". Then run createLogoWave2Form() once.
 * Layout: 12 logos per person in 3 sections of 4 logos (birth month picks version 1 or 2).
 */
function createLogoWave2Form() {
  const FOLDER_NAME = 'logo_wave2_images';

  // ---------- logos: [version, position, code, industry, brand (not shown)] ----------
  const LOGOS = [
    [1, 1, 'L01', 'Beauty & personal care', 'Natura Siberica'],
    [1, 2, 'L02', 'Fashion, apparel & footwear', 'hummel'],
    [1, 3, 'L03', 'Non-alcoholic beverages', 'Lurisia'],
    [1, 4, 'L04', 'Packaged food & snacks', 'Amedei'],
    [1, 5, 'L05', 'Fashion, apparel & footwear', 'Payless'],
    [1, 6, 'L06', 'Non-alcoholic beverages', 'Coca-Cola Zero'],
    [1, 7, 'L07', 'Packaged food & snacks', 'Quaker Oats'],
    [1, 8, 'L08', 'Beauty & personal care', 'Colgate'],
    [1, 9, 'L09', 'Non-alcoholic beverages', 'Kofola'],
    [1, 10, 'L10', 'Packaged food & snacks', 'Taffel'],
    [1, 11, 'L11', 'Beauty & personal care', 'Omorovicza'],
    [1, 12, 'L12', 'Fashion, apparel & footwear', 'Rodd & Gunn'],
    [2, 1, 'L13', 'Fashion, apparel & footwear', 'Faguo'],
    [2, 2, 'L14', 'Beauty & personal care', 'Urtekram'],
    [2, 3, 'L15', 'Packaged food & snacks', 'Kraš'],
    [2, 4, 'L16', 'Non-alcoholic beverages', 'Fructal'],
    [2, 5, 'L17', 'Non-alcoholic beverages', '7UP'],
    [2, 6, 'L18', 'Fashion, apparel & footwear', 'Reebok'],
    [2, 7, 'L19', 'Beauty & personal care', 'CoverGirl'],
    [2, 8, 'L20', 'Packaged food & snacks', 'Heinz'],
    [2, 9, 'L21', 'Packaged food & snacks', 'Maison Dandoy'],
    [2, 10, 'L22', 'Non-alcoholic beverages', 'Radenska'],
    [2, 11, 'L23', 'Fashion, apparel & footwear', 'Mammut'],
    [2, 12, 'L24', 'Beauty & personal care', 'Magrada']
  ];
  const N_PER_VERSION = 12;
  const ATTENTION_POSITION = 6;
  const ATTENTION_ROW = 'For this row, please select 4';
  const ROWS = ['Approachable', 'Premium', 'Exciting'];
  const COLUMNS = ['1', '2', '3', '4', '5', '6', '7'];
  const DEFINITIONS =
    'APPROACHABLE: friendly, warm and easy to relate to. The opposite is cold, distant or formal.\n' +
    'PREMIUM: luxurious, upscale and prestigious, worth paying extra for. The opposite is basic, budget or everyday.\n' +
    'EXCITING: energetic, bold and lively. The opposite is calm, quiet or subdued.\n' +
    'A logo can be high on one and low on another, so judge each on its own.';

  // ---------- images: check everything exists before building anything ----------
  const folders = DriveApp.getFoldersByName(FOLDER_NAME);
  if (!folders.hasNext()) throw new Error('Drive folder "' + FOLDER_NAME + '" not found. Upload L01.png to L24.png first.');
  const folder = folders.next();
  const getImage = function (name) {            // newest file if a name is duplicated
    const it = folder.getFilesByName(name);
    let best = null;
    while (it.hasNext()) {
      const f = it.next();
      if (!best || f.getLastUpdated() > best.getLastUpdated()) best = f;
    }
    if (!best) throw new Error('Missing image "' + name + '" in Drive folder "' + FOLDER_NAME + '".');
    return best.getBlob();
  };
  const images = {};
  LOGOS.forEach(function (l) { images[l[2]] = getImage(l[2] + '.png'); });

  // ---------- form settings ----------
  const form = FormApp.create('Logo Check!');
  form.setTitle('Logo Check!');
  form.setDescription([
    'Thank you for taking part! This short survey is part of a marketing research project at IIM Ahmedabad about how people perceive brand logos. It takes about 2-3 minutes.',
    'HOW IT WORKS\nYou will see 12 logos on 3 short pages (4 logos per page). Each logo comes with its industry. For each logo, rate three things on a scale from 1 to 7.',
    'PLEASE KEEP IN MIND\nGo with your first impression. Judge only how the LOGO looks, not how you feel about the company, its products or its prices. There are no right or wrong answers.',
    'YOUR PRIVACY\nYour answers are anonymous. We do not collect your name or email, and the answers are used only for this academic project. By continuing, you agree to take part.'
  ].join('\n\n'));
  form.setCollectEmail(false);
  form.setProgressBar(true);
  form.setShowLinkToRespondAgain(false);
  form.setConfirmationMessage('Thank you for taking part! Your answers have been recorded and will help our research on how people see brand logos.');

  // ---------- page 1: birth month (decides the version; choices are set at the end) ----------
  const monthItem = form.addMultipleChoiceItem()
      .setTitle('In which month were you born?')
      .setHelpText('This only decides which set of logos you see.')
      .setRequired(true);

  // ---------- one version: 3 sections of 4 logos + "Almost done" page ----------
  const LOGOS_PER_SECTION = 4;
  const firstPage = {};                           // version -> first section's page break
  [1, 2].forEach(function (v) {
    const logos = LOGOS.filter(function (l) { return l[0] === v; })
                       .sort(function (a, b) { return a[1] - b[1]; });
    logos.forEach(function (l) {
      const pos = l[1], code = l[2], industry = l[3];

      // start a new section before logos 1, 5 and 9
      if ((pos - 1) % LOGOS_PER_SECTION === 0) {
        const last = Math.min(pos + LOGOS_PER_SECTION - 1, N_PER_VERSION);
        const pb = form.addPageBreakItem()
            .setTitle('Logos ' + pos + '-' + last + ' of ' + N_PER_VERSION)
            .setHelpText(pos === 1 ? DEFINITIONS : 'Rate each logo below on all three rows.');
        if (pos === 1) firstPage[v] = pb;
      }

      form.addImageItem()
          .setTitle('Logo ' + pos + ' of ' + N_PER_VERSION + '  |  Industry: ' + industry)
          .setImage(images[code])
          .setAlignment(FormApp.Alignment.CENTER);

      form.addGridItem()
          .setTitle('Logo ' + pos + ' of ' + N_PER_VERSION + ' (' + code + ')')   // code is used in the analysis
          .setHelpText('Industry: ' + industry + '. 1 = not at all, 7 = very much')
          .setRows(pos === ATTENTION_POSITION ? ROWS.concat([ATTENTION_ROW]) : ROWS)
          .setColumns(COLUMNS)
          .setRequired(true);
    });

    // familiarity check for this version's 12 brands
    form.addPageBreakItem().setTitle('Almost done');
    form.addCheckboxItem()
        .setTitle('Which of these brands did you know before today? Tick all that apply.')
        .setChoiceValues(logos.map(function (l) { return l[4]; }).concat(['None of these']))
        .setRequired(true);
  });

  // ---------- navigation ----------
  // Odd birth months -> version 1, even -> version 2.
  const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June',
                  'July', 'August', 'September', 'October', 'November', 'December'];
  monthItem.setChoices(MONTHS.map(function (m, i) {
    return monthItem.createChoice(m, i % 2 === 0 ? firstPage[1] : firstPage[2]);
  }));
  // After version 1's "Almost done" page, skip version 2 and submit the form.
  // (setGoToPage on a page break = where to go after the page BEFORE it.)
  // Version 2's "Almost done" page is the last page, so it submits on its own.
  firstPage[2].setGoToPage(FormApp.PageNavigationType.SUBMIT);

  // ---------- responses sheet + links ----------
  const ss = SpreadsheetApp.create('Logo Check responses');
  form.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());

  Logger.log('Edit URL: ' + form.getEditUrl());
  Logger.log('Respondent link: ' + form.getPublishedUrl());
  Logger.log('Responses sheet: ' + ss.getUrl());
}
