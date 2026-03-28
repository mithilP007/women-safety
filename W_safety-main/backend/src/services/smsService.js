const axios = require('axios');

const sendFast2SMS = async (numbers, message) => {
  const apiKey = process.env.FAST2SMS_API_KEY;
  if (!apiKey) {
    console.warn('[Fast2SMS] API Key missing. Logging message to console instead.');
    console.log(`[FAST2SMS SIMULATION] To: ${numbers}, Msg: ${message}`);
    return;
  }

  let cleanNumbers = numbers.toString().replace(/\D/g, '');
  if (cleanNumbers.length > 10 && cleanNumbers.startsWith('91')) {
    cleanNumbers = cleanNumbers.substring(2);
  } else if (cleanNumbers.length > 10) {
    cleanNumbers = cleanNumbers.slice(-10);
  }

  try {
    await axios.post('https://www.fast2sms.com/dev/bulkV2', {
      route: 'q',
      message: message,
      numbers: cleanNumbers,
    }, {
      headers: {
        'authorization': apiKey
      }
    });
    console.log(`[Fast2SMS] Success: SMS sent to ${numbers}`);
  } catch (error) {
    if (error.response) {
      console.error('[Fast2SMS] Error Detail:', JSON.stringify(error.response.data, null, 2));
    } else {
      console.error('[Fast2SMS] Error:', error.message);
    }
    throw new Error('Failed to send SMS via Fast2SMS');
  }
};

const sendOTPSMS = async ({ to, otp, purpose }) => {
  const action = purpose === 'login' ? 'login' : 'verify your account';
  const expires = process.env.OTP_EXPIRES_MINUTES || 10;
  const message = `Your verification code is: ${otp}\nUse it to ${action}. Valid for ${expires} minutes.`;

  let formattedTo = to.toString().replace(/\D/g, '');
  if (formattedTo.length === 10) formattedTo = `+91${formattedTo}`;

  await sendFast2SMS(formattedTo, message);
};

const sendGuardianAlert = async ({ to, victimName, guardianName, intent = 'DISTRESS', lastMessage = '', time_sent = '', location = '' }) => {
  let formattedTo = to.toString().replace(/\D/g, '');
  if (formattedTo.length === 10) formattedTo = `+91${formattedTo}`;

  let alertBody = '';
  if (intent === 'CRISIS') {
    alertBody = `🚨 ALERT HIGH: Hi ${guardianName}, your contact ${victimName} is in IMMEDIATE DANGER! PLEASE CHECK ON HER IMMEDIATELY! 
[REPORT]
Time: ${time_sent}
Msg: "${lastMessage}"
Location: ${location}`;
  } else {
    alertBody = `⚠️ DISTRESS ALERT: Hi ${guardianName}, your contact ${victimName} is highly distressed. PLEASE SEE HER IMMEDIATELY!
[REPORT]
Time: ${time_sent}
Msg: "${lastMessage}"`;
  }

  await sendFast2SMS(formattedTo, alertBody);
};

module.exports = { sendOTPSMS, sendGuardianAlert };