function createLogoSurveyForm() {
  const FOLDER_NAME = 'logo_survey_images';
  const PAIR_COUNT = 8;

  const folders = DriveApp.getFoldersByName(FOLDER_NAME);
  if (!folders.hasNext()) throw new Error('Drive folder "' + FOLDER_NAME + '" not found. Upload the 10 images first.');
  const folder = folders.next();
  // If a name appears more than once in the folder, use the most recently updated file.
  const img = function (name) {
    const it = folder.getFilesByName(name);
    let best = null;
    while (it.hasNext()) {
      const f = it.next();
      if (!best || f.getLastUpdated() > best.getLastUpdated()) best = f;
    }
    if (!best) throw new Error('Missing image "' + name + '" in Drive folder "' + FOLDER_NAME + '".');
    return best.getBlob();
  };

  const form = FormApp.create('Logo Race!');
  form.setTitle('Logo Race!');
  form.setDescription([
    'Thank you for taking part! This short survey is part of a marketing research project at IIM Ahmedabad about how people perceive brand logos. It takes about 2 minutes.',
    'HOW IT WORKS\nYou will see 8 pairs of logos. The two logos in each pair come from the same industry and are shown side by side as Logo A and Logo B. For every pair you answer the same three quick questions on a scale from 1 to 7: the closer your answer is to 1, the more Logo A fits the question; the closer to 7, the more Logo B fits. Choose 4 if both logos look about equal.',
    'WHAT WE ARE ASKING\nThe three questions are about how approachable, how premium and how exciting a logo looks. Each one is explained on the next page, and a short reminder sits under every question.',
    'PLEASE KEEP IN MIND\nGo with your first impression. Judge only how the LOGO looks, not how you feel about the company, its products or its prices. There are no right or wrong answers.',
    'YOUR PRIVACY\nYour answers are anonymous. We do not collect your name or email, and the answers are used only for this academic project. By continuing, you agree to take part.'
  ].join('\n\n'));
  form.setCollectEmail(false);
  form.setProgressBar(true);
  form.setShowLinkToRespondAgain(false);
  form.setConfirmationMessage('Thank you! Your answers have been recorded.');

  form.addImageItem().setImage(img('00_banner.png')).setAlignment(FormApp.Alignment.CENTER);

  form.addPageBreakItem()
      .setTitle('The three questions')
      .setHelpText('Before you start, here is what each question means. A logo can score high on one and low on another, ' +
                   'so please judge each question on its own.\n\n' +
                   'APPROACHABLE: friendly, warm and easy to relate to. It feels welcoming, like a brand you would be comfortable talking to. The opposite is cold, distant or formal.\n\n' +
                   'PREMIUM: luxurious, upscale and prestigious. It looks high-end, like something worth paying extra for. The opposite is basic, budget or everyday.\n\n' +
                   'EXCITING: energetic, bold and lively. It grabs your attention and feels full of energy. The opposite is calm, quiet or subdued.');
  form.addImageItem().setImage(img('01_guide.png')).setAlignment(FormApp.Alignment.CENTER);

  const QUESTIONS = [
    {title: 'Which logo looks more APPROACHABLE?', help: 'Friendly, warm and easy to relate to. Choose 4 if both look about equally approachable.'},
    {title: 'Which logo looks more PREMIUM?', help: 'Luxurious, upscale and prestigious. Choose 4 if both look about equally premium.'},
    {title: 'Which logo looks more EXCITING?', help: 'Energetic, bold and lively. Choose 4 if both look about equally exciting.'}
  ];
  for (let n = 1; n <= PAIR_COUNT; n++) {
    form.addPageBreakItem()
        .setTitle('Pair ' + n + ' of ' + PAIR_COUNT)
        .setHelpText('Compare Logo A (left) and Logo B (right). On each scale below: 1 = Logo A much more, 4 = both about equal, 7 = Logo B much more.');
    form.addImageItem().setImage(img('pair_' + n + '.png')).setAlignment(FormApp.Alignment.CENTER);
    QUESTIONS.forEach(function (q) {
      form.addScaleItem()
          .setTitle(n + '. ' + q.title)
          .setHelpText(q.help)
          .setBounds(1, 7)
          .setLabels('Logo A much more', 'Logo B much more')
          .setRequired(true);
    });
  }

  Logger.log('Share this link: ' + form.getPublishedUrl());
  Logger.log('Edit the form: ' + form.getEditUrl());
}
