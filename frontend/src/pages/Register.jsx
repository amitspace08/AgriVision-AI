import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import Card from '../components/common/Card';
import Input from '../components/common/Input';
import Button from '../components/common/Button';
import { FiUser, FiMail, FiLock, FiMapPin, FiCpu, FiTrendingUp } from 'react-icons/fi';

const Register = () => {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [state, setState] = useState('Maharashtra');
  const [district, setDistrict] = useState('Pune');
  const [market, setMarket] = useState('Pune (APMC)');
  const [preferredCrop, setPreferredCrop] = useState('Tomato');
  
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const { register, login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setIsLoading(true);

    try {
      const location = { state, district, market };
      // 1. Create account
      await register(name, email, password, location, preferredCrop);
      // 2. Automate login on success
      await login(email, password);
      navigate('/');
    } catch (err) {
      setError(err);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-dark-950 flex flex-col justify-center items-center p-4 relative overflow-hidden">
      {/* Decorative backdrop blobs */}
      <div className="absolute top-1/4 right-1/4 w-96 h-96 bg-brand-500/10 rounded-full blur-3xl animate-pulse-slow" />
      <div className="absolute bottom-1/4 left-1/4 w-96 h-96 bg-emerald-500/5 rounded-full blur-3xl animate-pulse-slow [animation-delay:2.s]" />

      <div className="w-full max-w-xl relative z-10 animate-slide-up">
        {/* Branding header */}
        <div className="flex flex-col items-center gap-3 mb-6">
          <div className="w-12 h-12 rounded-2xl bg-brand-600 flex items-center justify-center glow-border-green shadow-lg shadow-brand-500/20">
            <FiCpu className="text-2xl text-white" />
          </div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-100 glow-text-green">
            Create Farm Profile
          </h1>
          <p className="text-sm text-slate-400 text-center">
            Register to join AgriVision AI and access diagnostic and market rates
          </p>
        </div>

        {/* Form Card */}
        <Card className="shadow-2xl">
          <form onSubmit={handleSubmit} className="flex flex-col gap-6">
            {error && (
              <div className="p-4 rounded-xl bg-rose-500/10 border border-rose-500/20 text-rose-400 text-xs font-semibold animate-fade-in">
                {error}
              </div>
            )}

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Left Column: Account Details */}
              <div className="flex flex-col gap-4">
                <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest border-b border-slate-800 pb-2">
                  Account Credentials
                </h3>
                
                <Input
                  label="Full Name"
                  placeholder="e.g. Ramesh Patel"
                  icon={FiUser}
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  required
                />

                <Input
                  label="Email Address"
                  type="email"
                  placeholder="e.g. ramesh@gmail.com"
                  icon={FiMail}
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                />

                <Input
                  label="Create Password"
                  type="password"
                  placeholder="At least 6 chars"
                  icon={FiLock}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                />
              </div>

              {/* Right Column: Agricultural Preferences */}
              <div className="flex flex-col gap-4">
                <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest border-b border-slate-800 pb-2">
                  Farming Location & Crop
                </h3>
                
                <Input
                  label="State"
                  placeholder="e.g. Maharashtra"
                  icon={FiMapPin}
                  value={state}
                  onChange={(e) => setState(e.target.value)}
                  required
                />

                <div className="grid grid-cols-2 gap-4">
                  <Input
                    label="District"
                    placeholder="e.g. Pune"
                    value={district}
                    onChange={(e) => setDistrict(e.target.value)}
                    required
                  />
                  <Input
                    label="Mandi Market"
                    placeholder="e.g. Pune (APMC)"
                    value={market}
                    onChange={(e) => setMarket(e.target.value)}
                    required
                  />
                </div>

                <div className="flex flex-col gap-1.5">
                  <label className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                    Preferred Crop
                  </label>
                  <div className="relative">
                    <select
                      value={preferredCrop}
                      onChange={(e) => setPreferredCrop(e.target.value)}
                      className="w-full px-4 py-3 rounded-xl text-sm glass-input text-slate-100 bg-slate-900 border border-slate-800 focus:border-brand-500/50 appearance-none focus:outline-none"
                    >
                      <option value="Tomato">Tomato (Tamatar)</option>
                      <option value="Potato">Potato (Aloo)</option>
                      <option value="Corn">Corn (Makka)</option>
                      <option value="Grape">Grape (Angoor)</option>
                      <option value="Apple">Apple (Seb)</option>
                    </select>
                    <div className="pointer-events-none absolute inset-y-0 right-0 flex items-center px-4 text-slate-400">
                      <FiTrendingUp />
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <Button
              type="submit"
              variant="primary"
              isLoading={isLoading}
              className="w-full py-3 mt-2"
            >
              Initialize Profile & Login
            </Button>
          </form>
        </Card>

        {/* Footnote */}
        <p className="text-center text-sm text-slate-500 mt-6">
          Already registered?{' '}
          <Link to="/login" className="text-brand-400 hover:text-brand-300 font-semibold transition-colors">
            Sign in here
          </Link>
        </p>
      </div>
    </div>
  );
};

export default Register;
