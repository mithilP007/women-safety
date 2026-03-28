require('dotenv').config();
const { sendOTPSMS, sendGuardianAlert } = require('./src/services/smsService');

async function testSMS() {
  console.log('Testing Fast2SMS...');
  try {
    // Test OTP
    await sendOTPSMS({
      to: '7676342898', // Sending to the user's phone if provided
      otp: '123456',
      purpose: 'login'
    });
    console.log('✅ OTP Test finished (check logs above)');

    // Test Alert
    await sendGuardianAlert({
      to: '7676342898',
      victimName: 'Mithil',
      guardianName: 'Guardian',
      intent: 'CRISIS',
      lastMessage: 'Help me, I am being followed!',
      time_sent: '04:20 PM, 28 Mar 2026',
      location: 'Live Tracking Active'
    });
    console.log('✅ Alert Test finished (check logs above)');
  } catch (err) {
    console.error('❌ Test failed:', err.message);
  }
}

testSMS();
