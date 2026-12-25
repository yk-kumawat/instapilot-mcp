export async function sendOtpEmail(env, { email, otp, type }) {
    const subject =
        type === "sign-in"
            ? "Your InstaPilot login code"
            : "Verify your InstaPilot email";

    const html = `
        <div style="font-family: Arial, sans-serif; max-width: 480px; margin: auto;">
            <h2>InstaPilot</h2>
            <p>Your verification code is:</p>
            <h1 style="letter-spacing: 8px;">${otp}</h1>
            <p>This code is valid for a limited time. Do not share it with anyone.</p>
            <p>If you did not request this code, you can ignore this email.</p>
        </div>
    `;

    let mailer;

    try {
        const { WorkerMailer } = await import("@workermailer/smtp");

        mailer = await WorkerMailer.connect({
            host: "smtp.gmail.com",
            port: 465,
            secure: true,
            authType: "plain",
            credentials: {
                username: env.SMTP_USERNAME,
                password: env.SMTP_PASSWORD,
            },
        });

        await mailer.send({
            from: {
                name: "InstaPilot",
                email: env.SMTP_USERNAME,
            },
            to: email,
            subject,
            text: `Your InstaPilot verification code is ${otp}. Do not share it with anyone.`,
            html,
        });
    } catch (error) {
        console.error(
            "Gmail SMTP email delivery failed:",
            error instanceof Error ? error.message : error
        );

        throw new Error("Unable to send verification email.");
    } finally {
        if (mailer) {
            try {
                await mailer.close();
            } catch (error) {
                console.error("SMTP connection close failed:", error);
            }
        }
    }
}