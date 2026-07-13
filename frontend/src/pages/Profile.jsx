import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import Card from '../components/common/Card';
import Input from '../components/common/Input';
import Button from '../components/common/Button';
import { FiUser, FiMail, FiMapPin, FiCpu, FiCheck } from 'react-icons/fi';

const Profile = () => {
  const { user, updateProfile } = useAuth();
  
  const [name, setName] = useState(user?.name || '');
  const [state, setState] = useState(user?.location?.state || '');
  const [district, setDistrict] = useState(user?.location?.district || '');
  const [market, setMarket] = useState(user?.location?.market || '');
  const [preferredCrop, setPreferredCrop] = useState(user?.preferred_crop || 'Tomato');
  
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [isSaving, setIsSaving] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setMessage('');
    setError('');
    setIsSaving(true);

    try {
      const payload = {
        name,
        location: { state, district, market },
        preferred_crop: preferredCrop
      };
      await updateProfile(payload);
      setMessage('Profile settings updated successfully!');
    } catch (err) {
      console.error(err);
      setError(err || 'Failed to save changes.');
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto flex flex-col gap-6 animate-fade-in">
      <div>
        <h2 className="text-xl font-bold text-slate-100 tracking-wide border-l-4 border-brand-500 pl-3">
          Farm Profile Settings
        </h2>
        <p className="text-xs text-slate-500 mt-1">Configure your personal credentials and regional market filters</p>
      </div>

      <Card className="shadow-xl">
        <form onSubmit={handleSubmit} className="flex flex-col gap-6">
          {message && (
            <div className="p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-xs font-semibold flex items-center gap-2 animate-fade-in">
              <FiCheck className="text-base" /> {message}
            </div>
          )}

          {error && (
            <div className="p-4 rounded-xl bg-rose-500/10 border border-rose-500/20 text-rose-400 text-xs font-semibold animate-fade-in">
              {error}
            </div>
          )}

          {/* Account Section */}
          <div className="flex flex-col gap-4">
            <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest border-b border-slate-800 pb-2">
              Credentials
            </h3>

            <Input
              label="Full Name"
              icon={FiUser}
              value={name}
              onChange={(e) => setName(e.target.value)}
              required
            />

            <div className="flex flex-col gap-2">
              <label className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                Email Address (read-only)
              </label>
              <div className="relative flex items-center">
                <div className="absolute left-4 text-slate-500 flex items-center">
                  <FiMail className="text-lg" />
                </div>
                <input
                  type="email"
                  value={user?.email}
                  disabled
                  className="w-full px-4 py-3 pl-11 rounded-xl text-sm glass-input text-slate-400 bg-slate-900/40 border border-slate-850 cursor-not-allowed"
                />
              </div>
            </div>
          </div>

          {/* Agricultural Settings */}
          <div className="flex flex-col gap-4">
            <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest border-b border-slate-800 pb-2">
              APMC Mandi Coordinates
            </h3>

            <Input
              label="State"
              icon={FiMapPin}
              value={state}
              onChange={(e) => setState(e.target.value)}
              required
            />

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Input
                label="District"
                value={district}
                onChange={(e) => setDistrict(e.target.value)}
                required
              />
              <Input
                label="Mandi Market Center"
                value={market}
                onChange={(e) => setMarket(e.target.value)}
                required
              />
            </div>

            <div className="flex flex-col gap-1.5">
              <label className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                Preferred Crop Focus
              </label>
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
            </div>
          </div>

          <Button
            type="submit"
            variant="primary"
            isLoading={isSaving}
            className="w-full py-3 mt-2 shadow-lg shadow-brand-600/20"
          >
            Save Profile Settings
          </Button>
        </form>
      </Card>
    </div>
  );
};

export default Profile;
