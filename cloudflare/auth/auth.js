import { betterAuth } from "better-auth";
import { emailOTP } from "better-auth/plugins/email-otp";
import { sendOtpEmail } from "./email.js";

export function getAuthOptions(env) {
  return {
    appName: "InstaPilot",

    baseURL: env.BETTER_AUTH_URL,
    secret: env.BETTER_AUTH_SECRET,

    advanced: {
      skipTrailingSlashes: true,
    },

    database: env.DB,

    account: {
      accountLinking: {
        enabled: true,
        disableImplicitLinking: true,
        allowDifferentEmails: true,
      },
    },

    trustedOrigins: [env.APP_BASE_URL, "http://localhost:3000"],

    socialProviders: {
      google: {
        clientId: env.GOOGLE_CLIENT_ID,
        clientSecret: env.GOOGLE_CLIENT_SECRET,
        redirectURI: `${env.APP_BASE_URL}/api/auth/callback/google`,
      },
    },

    plugins: [
      emailOTP({
        async sendVerificationOTP({ email, otp, type }) {
          await sendOtpEmail(env, {
            email,
            otp,
            type,
          });
        },
      }),
    ],
  };
}

export function createAuth(env) {
  return betterAuth(getAuthOptions(env));
}
