
const express = require('express');
const { Resend } = require('resend');
const cors = require('cors');
require('dotenv').config();

const app = express();
const port = process.env.PORT || 5000;

// Initialize Resend
const resend = new Resend(process.env.RESEND_API_KEY);

// Middleware
app.use(cors({
  origin: process.env.NODE_ENV === 'production' 
    ? ['https://your-replit-app.replit.app'] 
    : ['http://localhost:8080', 'https://localhost:8080', 'https://b290a169-5e95-4742-90bb-f686de437fc5-00-3pmzqayd6126j.janeway.replit.dev']
}));
app.use(express.json());

// Health check endpoint
app.get('/health', (req, res) => {
  res.json({ status: 'ok', message: 'Email service is running' });
});

// Password reset email endpoint
app.post('/api/send-password-reset', async (req, res) => {
  try {
    const { email, resetLink } = req.body;

    if (!email || !resetLink) {
      return res.status(400).json({
        success: false,
        message: 'Email and reset link are required'
      });
    }

    const emailResult = await resend.emails.send({
      from: process.env.FROM_EMAIL || 'noreply@devjoint.com',
      to: email,
      subject: 'Reset Your DEVJOINT Password',
      html: generatePasswordResetHTML(resetLink),
      text: generatePasswordResetText(resetLink)
    });

    if (emailResult.error) {
      console.error('❌ Resend error:', emailResult.error);
      return res.status(500).json({
        success: false,
        message: 'Failed to send password reset email'
      });
    }

    console.log('✅ Password reset email sent successfully:', emailResult.data?.id);
    res.json({
      success: true,
      message: 'Password reset email sent successfully!'
    });

  } catch (error) {
    console.error('💥 Error sending password reset email:', error);
    res.status(500).json({
      success: false,
      message: 'Failed to send password reset email'
    });
  }
});

// Welcome email endpoint
app.post('/api/send-welcome', async (req, res) => {
  try {
    const { email, username } = req.body;

    if (!email || !username) {
      return res.status(400).json({
        success: false,
        message: 'Email and username are required'
      });
    }

    const emailResult = await resend.emails.send({
      from: process.env.FROM_EMAIL || 'noreply@devjoint.com',
      to: email,
      subject: 'Welcome to DEVJOINT! 🎉',
      html: generateWelcomeHTML(username),
      text: generateWelcomeText(username)
    });

    if (emailResult.error) {
      console.error('❌ Resend welcome email error:', emailResult.error);
      return res.status(500).json({
        success: false,
        message: 'Failed to send welcome email'
      });
    }

    console.log('✅ Welcome email sent successfully:', emailResult.data?.id);
    res.json({
      success: true,
      message: 'Welcome email sent successfully!'
    });

  } catch (error) {
    console.error('💥 Error sending welcome email:', error);
    res.status(500).json({
      success: false,
      message: 'Failed to send welcome email'
    });
  }
});

function generatePasswordResetHTML(resetLink) {
  return `
    <!DOCTYPE html>
    <html>
      <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Reset Your DEVJOINT Password</title>
        <style>
          body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; color: #333; }
          .container { max-width: 600px; margin: 0 auto; padding: 20px; }
          .header { text-align: center; margin-bottom: 30px; }
          .logo { font-size: 24px; font-weight: bold; color: #6366f1; }
          .button { display: inline-block; padding: 12px 24px; background-color: #6366f1; color: white; text-decoration: none; border-radius: 6px; margin: 20px 0; }
          .footer { margin-top: 30px; padding-top: 20px; border-top: 1px solid #eee; font-size: 14px; color: #666; }
          .warning { background-color: #fef2f2; padding: 15px; border-radius: 6px; border-left: 4px solid #ef4444; margin: 20px 0; }
        </style>
      </head>
      <body>
        <div class="container">
          <div class="header">
            <div class="logo">DEVJOINT</div>
            <h1>Reset Your Password</h1>
          </div>
          
          <p>Hi there!</p>
          
          <p>We received a request to reset your password for your DEVJOINT account. If you didn't make this request, you can safely ignore this email.</p>
          
          <p>To reset your password, click the button below:</p>
          
          <div style="text-align: center;">
            <a href="${resetLink}" class="button">Reset Password</a>
          </div>
          
          <p>Or copy and paste this link into your browser:</p>
          <p style="word-break: break-all; background-color: #f8f9fa; padding: 10px; border-radius: 4px; font-family: monospace;">${resetLink}</p>
          
          <div class="warning">
            <strong>⚠️ Security Notice:</strong>
            <p>This link will expire in 1 hour for security reasons. If you need to reset your password after that, please request a new reset link.</p>
          </div>
          
          <div class="footer">
            <p>Best regards,<br>The DEVJOINT Team</p>
            <p><small>If you're having trouble with the button above, copy and paste the URL into your web browser.</small></p>
          </div>
        </div>
      </body>
    </html>
  `;
}

function generatePasswordResetText(resetLink) {
  return `
Reset Your DEVJOINT Password

Hi there!

We received a request to reset your password for your DEVJOINT account. If you didn't make this request, you can safely ignore this email.

To reset your password, visit this link:
${resetLink}

⚠️ Security Notice:
This link will expire in 1 hour for security reasons. If you need to reset your password after that, please request a new reset link.

Best regards,
The DEVJOINT Team

If you're having trouble with the link above, copy and paste the URL into your web browser.
  `;
}

function generateWelcomeHTML(username) {
  return `
    <!DOCTYPE html>
    <html>
      <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Welcome to DEVJOINT!</title>
        <style>
          body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; color: #333; }
          .container { max-width: 600px; margin: 0 auto; padding: 20px; }
          .header { text-align: center; margin-bottom: 30px; }
          .logo { font-size: 24px; font-weight: bold; color: #6366f1; }
          .welcome-box { background-color: #f0f9ff; padding: 20px; border-radius: 8px; margin: 20px 0; }
          .button { display: inline-block; padding: 12px 24px; background-color: #6366f1; color: white; text-decoration: none; border-radius: 6px; margin: 10px 5px; }
          .footer { margin-top: 30px; padding-top: 20px; border-top: 1px solid #eee; font-size: 14px; color: #666; }
        </style>
      </head>
      <body>
        <div class="container">
          <div class="header">
            <div class="logo">DEVJOINT</div>
            <h1>Welcome to DEVJOINT! 🎉</h1>
          </div>
          
          <div class="welcome-box">
            <h2>Hi ${username}!</h2>
            <p>Welcome to DEVJOINT - the platform connecting talented developers with exciting opportunities!</p>
          </div>
          
          <p>You've successfully created your account and joined our community of developers and project creators.</p>
          
          <div class="footer">
            <p>Happy coding!<br>The DEVJOINT Team</p>
          </div>
        </div>
      </body>
    </html>
  `;
}

function generateWelcomeText(username) {
  return `
Welcome to DEVJOINT! 🎉

Hi ${username}!

Welcome to DEVJOINT - the platform connecting talented developers with exciting opportunities!

You've successfully created your account and joined our community of developers and project creators.

Happy coding!
The DEVJOINT Team
  `;
}

app.listen(port, '0.0.0.0', () => {
  console.log(`📧 Email service running on port ${port}`);
  console.log(`🔑 Resend API Key: ${process.env.RESEND_API_KEY ? 'Configured' : 'Missing'}`);
  console.log(`📬 From Email: ${process.env.FROM_EMAIL || 'noreply@devjoint.com'}`);
});
