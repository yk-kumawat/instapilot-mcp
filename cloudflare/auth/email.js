import { Resend } from "resend";

export async function sendOtpEmail(env, { email, otp, type }) {
    const resend = new Resend(env.RESEND_API_KEY);

    const subject =
        type === "sign-in"
            ? "Your InstaPilot login code"
            : "Verify your InstaPilot email";

    const { error } = await resend.emails.send({
        from: env.RESEND_FROM_EMAIL,
        to: email,
        subject,
        html: `
            <div style="font-family: Arial, sans-serif; max-width: 480px; margin: auto;">
                <h2>InstaPilot</h2>
                <p>Your verification code is:</p>
                <h1 style="letter-spacing: 8px;">${otp}</h1>
                <p>This code is valid for a limited time. Do not share it with anyone.</p>
                <p>If you did not request this code, you can ignore this email.</p>
            </div>
        `
    });

    if (error) {
        console.error("Resend email delivery failed:", error);
        throw new Error("Unable to send verification email.");
    }
}
