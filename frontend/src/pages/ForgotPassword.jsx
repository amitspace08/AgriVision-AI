import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import api from '../services/api';
import Card from '../components/common/Card';
import Input from '../components/common/Input';
import Button from '../components/common/Button';
import { FiMail, FiLock, FiCpu, FiKey, FiCheck } from 'react-icons/fi';

const ForgotPassword = () => {
  const [email, setEmail] = useState('');
  const [token, setToken] = useState('');
  const [newPassword, setNewPassword] = useState('');
  
  const [step, setStep] = useState(1); // 1: request code, 2: verify & reset
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [devToken, setDevToken] = useState(''); // Stores the mock token from API response

  const navigate = useNavigate();

  const handleRequestToken = async (e) => {
    e.preventDefault();
    setError('');
    setIsLoading(true);

    try {
      const res = await api.post('/auth/forgot-password', { email });
      setMessage(res.data.message);
      if (res.data.reset_token) {
        setDevToken(res.data.reset_token);
        setToken(res.data.reset_token); // Auto-fill for quick testing
      }
      setStep(2);
    } catch (err) {
      setError(err.response?.data?.detail || 'Request failed. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleResetPassword = async (e) => {
    e.preventDefault();
    setError('');
    setIsLoading(true);

    try {
      await api.post('/auth/reset-password', {
        email,
        token,
        new_password: newPassword
      });
      setMessage('Password reset successfully! Redirecting to login...');
      setTimeout(() => {
        navigate('/login');
      }, 2000);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to reset password.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-dark-950 flex flex-col justify-center items-center p-4 relative overflow-hidden">
      {/* Backdrop blur blobs */}
      <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-brand-500/10 rounded-full blur-3xl animate-pulse-slow" />
      <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-emerald-500/5 rounded-full blur-3xl animate-pulse-slow [animation-delay:2s]" />

      <div className="w-full max-w-md relative z-10 animate-slide-up">
        {/* Branding header */}
        <div className="flex flex-col items-center gap-3 mb-8">
          <div className="w-12 h-12 rounded-2xl bg-brand-600 flex items-center justify-center glow-border-green shadow-lg shadow-brand-500/20">
            <FiCpu className="text-2xl text-white" />
          </div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-100 glow-text-green">
            Reset Password
          </h1>
          <p className="text-sm text-slate-400 text-center">
            Recover your AgriVision AI account credentials
          </p>
        </div>

        {/* Card Form */}
        <Card className="shadow-2xl">
          {error && (
            <div className="p-4 mb-4 rounded-xl bg-rose-500/10 border border-rose-500/20 text-rose-400 text-xs font-semibold animate-fade-in">
              {error}
            </div>
          )}

          {message && (
            <div className="p-4 mb-4 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-xs font-semibold flex items-center gap-2 animate-fade-in">
              <FiCheck className="text-base" /> {message}
            </div>
          )}

          {step === 1 ? (
            <form onSubmit={handleRequestToken} className="flex flex-col gap-6">
              <Input
                label="Enter Registered Email"
                type="email"
                placeholder="e.g. farmer@agrivision.in"
                icon={FiMail}
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />

              <Button
                type="submit"
                variant="primary"
                isLoading={isLoading}
                className="w-full py-3"
              >
                Send Recovery Code
              </Button>
            </form>
          ) : (
            <form onSubmit={handleResetPassword} className="flex flex-col gap-6">
              {devToken && (
                <div className="p-3 rounded-xl bg-slate-800/40 border border-slate-700/50 text-slate-300 text-xs leading-relaxed">
                  🔧 **Development Tip**: The simulated 6-digit recovery code is <b className="text-brand-400 select-all">{devToken}</b> (Prefilled below).
                </div>
              )}

              <Input
                label="Recovery Code"
                type="text"
                placeholder="Enter 6-digit code"
                icon={FiKey}
                value={token}
                onChange={(e) => setToken(e.target.value)}
                required
              />

              <Input
                label="New Password"
                type="password"
                placeholder="Min 6 characters"
                icon={FiLock}
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                required
              />

              <Button
                type="submit"
                variant="primary"
                isLoading={isLoading}
                className="w-full py-3 shadow-lg shadow-brand-600/20"
              >
                Submit New Password
              </Button>
            </form>
          )}
        </Card>

        {/* Back Link */}
        <p className="text-center text-sm text-slate-500 mt-6">
          Remembered your password?{' '}
          <Link to="/login" className="text-brand-400 hover:text-brand-300 font-semibold transition-colors">
            Back to login
          </Link>
        </p>
      </div>
    </div>
  );
};

export default ForgotPassword;
