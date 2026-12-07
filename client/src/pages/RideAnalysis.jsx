import { useEffect, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Link, useParams } from "react-router-dom";

import {
  AlertTriangle,
  ArrowLeft,
  Bot,
  Check,
  Copy,
  IndianRupee,
  Clock3,
  MapPin,
  MessageSquareText,
  ShieldAlert,
  Sparkles,
  TrendingDown,
  X,
} from "lucide-react";

import Layout from "../components/layout/Layout";
import { getRideAnalysis } from "../api/analysis";
import { apiErrorMessage } from "../api/client";

function RideAnalysis() {
  const [showComplaint, setShowComplaint] = useState(false);
  const [copied, setCopied] = useState(false);

  const { id } = useParams();
  const [result, setResult] = useState(null);

  useEffect(() => {
    if (!id) return;
    const controller = new AbortController();
    getRideAnalysis(id, controller.signal).then(({ data }) => {
      if (!controller.signal.aborted) setResult({ id, ride: data });
    }).catch((err) => {
      if (!controller.signal.aborted) setResult({ id, error: apiErrorMessage(err) });
    });
    return () => controller.abort();
  }, [id]);

  const ride = result?.id === id ? result?.ride : null;
  if (!ride) {
    return (
      <Layout>
        <p role="status">{id ? (result?.id === id && result?.error) || "Loading analysis…" : "Analyze a ride to see its results."}</p>
        <Link to="/add-ride" className="text-green-400">Back to ride entry</Link>
      </Layout>
    );
  }

  const shortfall = Math.max(0, ride.expected_fare - ride.offered_fare);
  const formatMoney = (value) => `₹${value.toFixed(2)}`;
  const complaintText = `Subject: Request for Review of Ride Payment

Hello ${ride.platform} Support,

Could you review the payout for this ride? I recorded ${formatMoney(ride.offered_fare)} for ${ride.distance_km} km and ${ride.duration_minutes} minutes.

VeroPay estimated fair compensation at ${formatMoney(ride.expected_fare)}. Please confirm how the platform calculated the payout and whether any adjustment applies.

Thank you,
Delivery Partner`;

  const copyComplaint = async () => {
    try {
      await navigator.clipboard.writeText(complaintText);
      setCopied(true);

      setTimeout(() => {
        setCopied(false);
      }, 2000);
    } catch {
      setCopied(false);
    }
  };

  return (
    <Layout>
      <motion.div
        initial={{ opacity: 0, y: 15 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4 }}
        className="max-w-5xl mx-auto"
      >
        {/* Back */}
        <Link
          to="/add-ride"
          className="inline-flex items-center gap-2 text-gray-400 hover:text-white transition mb-7"
        >
          <ArrowLeft size={17} />
          Back to ride entry
        </Link>

        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center gap-2 text-green-400 mb-3">
            <Sparkles size={18} />

            <span className="text-sm font-semibold">
              VeroPay AI Analysis
            </span>
          </div>

          <h1 className="text-4xl font-bold">
            Ride analysis
          </h1>

          <p className="text-gray-400 mt-3">
            VeroPay analyzed your payout, distance and working time.
          </p>
        </div>

        {/* Underpayment Warning */}
        <div className="bg-red-500/5 border border-red-500/20 rounded-2xl p-8 mb-6">
          <div className="flex items-start justify-between gap-8">

            <div className="flex items-start gap-5">
              <div className="bg-red-500/10 p-4 rounded-2xl">
                <ShieldAlert
                  size={30}
                  className="text-red-400"
                />
              </div>

              <div>
                <div className="flex items-center gap-3 mb-3">
                  <span className="text-red-400 text-sm font-semibold">
                    {shortfall > 0 ? "BELOW FAIR-FARE ESTIMATE" : "MEETS FAIR-FARE ESTIMATE"}
                  </span>

                  <span className="bg-red-500/10 text-red-400 text-xs px-2.5 py-1 rounded-full">
                    ESTIMATE
                  </span>
                </div>

                <h2 className="text-3xl font-bold">
                  {shortfall > 0 ? `Estimated gap of ${formatMoney(shortfall)}` : "No estimated fare gap"}
                </h2>

                <p className="text-gray-400 mt-3 max-w-2xl leading-7">
                  Estimate based on the submitted ride details and Version 1 cost assumptions.
                </p>
              </div>
            </div>

            <div className="hidden md:block text-right shrink-0">
              <p className="text-gray-500 text-sm">
                Fairness Score
              </p>

              <p className="text-4xl font-bold text-yellow-400 mt-2">
                {ride.fairness_score}
              </p>

              <p className="text-gray-500 text-sm">
                / 100
              </p>
            </div>

          </div>
        </div>

        {/* Payment Stats */}
        <div className="grid md:grid-cols-3 gap-5 mb-6">

          <div className="bg-[#131C2E] border border-white/5 rounded-2xl p-6">
            <div className="flex items-center gap-2 text-gray-400 text-sm">
              <IndianRupee size={17} />
              Entered fare
            </div>

            <p className="text-3xl font-bold mt-4">
              {formatMoney(ride.offered_fare)}
            </p>

            <p className="text-gray-500 text-sm mt-2">
              Fare provided for analysis
            </p>
          </div>

          <div className="bg-[#131C2E] border border-green-500/10 rounded-2xl p-6">
            <div className="flex items-center gap-2 text-gray-400 text-sm">
              <Check
                size={17}
                className="text-green-400"
              />
              Estimated fair pay
            </div>

            <p className="text-3xl font-bold text-green-400 mt-4">
              {formatMoney(ride.expected_fare)}
            </p>

            <p className="text-gray-500 text-sm mt-2">
              VeroPay estimate
            </p>
          </div>

          <div className="bg-[#131C2E] border border-red-500/10 rounded-2xl p-6">
            <div className="flex items-center gap-2 text-gray-400 text-sm">
              <TrendingDown
                size={17}
                className="text-red-400"
              />
              Pay difference
            </div>

            <p className="text-3xl font-bold text-red-400 mt-4">
              {formatMoney(shortfall)}
            </p>

            <p className="text-gray-500 text-sm mt-2">
              Estimate below fair fare
            </p>
          </div>

        </div>

        {/* Ride Details */}
        <div className="bg-[#131C2E] border border-white/5 rounded-2xl p-7 mb-6">

          <p className="text-gray-400 text-sm mb-5">
            RIDE DETAILS
          </p>

          <div className="grid md:grid-cols-4 gap-6">

            <div>
              <p className="text-gray-500 text-sm">
                Platform
              </p>

              <p className="font-semibold mt-2">
                {ride.platform}
              </p>
            </div>

            <div>
              <div className="flex items-center gap-2 text-gray-500 text-sm">
                <MapPin size={15} />
                Distance
              </div>

              <p className="font-semibold mt-2">
                {ride.distance_km} km
              </p>
            </div>

            <div>
              <div className="flex items-center gap-2 text-gray-500 text-sm">
                <Clock3 size={15} />
                Duration
              </div>

              <p className="font-semibold mt-2">
                {ride.duration_minutes} minutes
              </p>
            </div>

            <div>
              <p className="text-gray-500 text-sm">
                Effective rate
              </p>

              <p className="font-semibold mt-2">
                {formatMoney(ride.offered_fare / ride.distance_km)}/km
              </p>
            </div>

          </div>
        </div>

        {/* AI Explanation */}
        <div className="bg-[#131C2E] border border-white/5 rounded-2xl p-8 mb-6">

          <div className="flex items-start gap-5">

            <div className="bg-green-500/10 p-3 rounded-xl shrink-0">
              <Bot
                size={25}
                className="text-green-400"
              />
            </div>

            <div>
              <div className="flex items-center gap-3 mb-3">

                <h2 className="text-xl font-bold">
                  How VeroPay scored this ride
                </h2>

                <span className="bg-green-500/10 text-green-400 text-xs px-2 py-1 rounded-full">
                  Version 1
                </span>

              </div>

              <p className="text-gray-300 leading-8">
                {ride.ai_explanation}
              </p>
            </div>

          </div>
        </div>

        {/* Recommendation */}
        <div className="bg-green-500/5 border border-green-500/15 rounded-2xl p-7 mb-8">

          <div className="flex gap-4">

            <AlertTriangle
              size={23}
              className="text-green-400 shrink-0 mt-1"
            />

            <div>
              <p className="font-semibold text-green-400">
                VeroPay Recommendation
              </p>

              <p className="text-gray-300 mt-2 leading-7">
                {ride.recommendation}
              </p>
            </div>

          </div>
        </div>

        {/* Actions */}
        <div className="grid md:grid-cols-3 gap-4 pb-10">

          <button
            disabled={shortfall === 0}
            onClick={() => setShowComplaint(true)}
            className="
              bg-green-500
              hover:bg-green-400
              text-[#07110B]
              font-bold
              py-4
              px-5
              rounded-xl
              transition
              flex
              items-center
              justify-center
              gap-2
              cursor-pointer
            "
          >
            <MessageSquareText size={19} />
            Draft Payment Review
          </button>

          <Link
            to="/chat"
            className="
              bg-[#131C2E]
              hover:bg-[#19253A]
              border
              border-white/10
              font-semibold
              py-4
              px-5
              rounded-xl
              transition
              flex
              items-center
              justify-center
              gap-2
            "
          >
            <Bot size={19} />
            Ask VeroPay AI
          </Link>

          <Link
            to="/add-ride"
            className="
              bg-[#131C2E]
              hover:bg-[#19253A]
              border
              border-white/10
              font-semibold
              py-4
              px-5
              rounded-xl
              transition
              flex
              items-center
              justify-center
              gap-2
              cursor-pointer
            "
          >
            Analyze Another Ride
          </Link>

        </div>

      </motion.div>


      {/* Complaint Modal */}
      <AnimatePresence>

        {showComplaint && (

          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="
              fixed
              inset-0
              z-[100]
              bg-black/70
              backdrop-blur-sm
              flex
              items-center
              justify-center
              p-5
            "
            onClick={() => setShowComplaint(false)}
          >

            <motion.div
              initial={{
                opacity: 0,
                scale: 0.96,
                y: 15,
              }}
              animate={{
                opacity: 1,
                scale: 1,
                y: 0,
              }}
              exit={{
                opacity: 0,
                scale: 0.96,
              }}
              transition={{
                duration: 0.2,
              }}
              onClick={(event) => event.stopPropagation()}
              className="
                bg-[#131C2E]
                border
                border-white/10
                rounded-2xl
                w-full
                max-w-3xl
                max-h-[85vh]
                overflow-hidden
                shadow-2xl
              "
            >

              {/* Modal Header */}
              <div className="flex items-start justify-between p-7 border-b border-white/5">

                <div className="flex items-start gap-4">

                  <div className="bg-green-500/10 p-3 rounded-xl">
                    <Sparkles
                      size={22}
                      className="text-green-400"
                    />
                  </div>

                  <div>
                    <p className="text-green-400 text-sm font-semibold">
                      PAYMENT REVIEW DRAFT
                    </p>

                    <h2 className="text-2xl font-bold mt-1">
                      Payment Review Request
                    </h2>

                    <p className="text-gray-500 text-sm mt-2">
                      Generated from your ride analysis.
                    </p>
                  </div>

                </div>

                <button
                  onClick={() => setShowComplaint(false)}
                  className="text-gray-500 hover:text-white transition cursor-pointer p-2"
                >
                  <X size={21} />
                </button>

              </div>


              {/* Complaint */}
              <div className="p-7 overflow-y-auto max-h-[55vh]">

                <div
                  className="
                    bg-[#0B1220]
                    border
                    border-white/5
                    rounded-xl
                    p-6
                  "
                >

                  <p className="text-gray-300 whitespace-pre-line leading-7 text-sm">
                    {complaintText}
                  </p>

                </div>


                {/* AI note */}
                <div className="flex items-start gap-3 mt-5 text-sm text-gray-500">

                  <ShieldAlert
                    size={17}
                    className="text-green-400 shrink-0 mt-0.5"
                  />

                  <p>
                    Review the generated request before sending it to
                    the platform. VeroPay does not submit complaints
                    automatically.
                  </p>

                </div>

              </div>


              {/* Modal Actions */}
              <div className="p-6 border-t border-white/5 flex justify-end gap-3">

                <button
                  onClick={() => setShowComplaint(false)}
                  className="
                    border
                    border-white/10
                    hover:bg-white/5
                    px-5
                    py-3
                    rounded-xl
                    font-semibold
                    transition
                    cursor-pointer
                  "
                >
                  Close
                </button>

                <button
                  onClick={copyComplaint}
                  className="
                    bg-green-500
                    hover:bg-green-400
                    text-[#07110B]
                    px-6
                    py-3
                    rounded-xl
                    font-bold
                    flex
                    items-center
                    gap-2
                    transition
                    cursor-pointer
                  "
                >

                  {copied ? (
                    <>
                      <Check size={18} />
                      Copied
                    </>
                  ) : (
                    <>
                      <Copy size={18} />
                      Copy Complaint
                    </>
                  )}

                </button>

              </div>

            </motion.div>

          </motion.div>

        )}

      </AnimatePresence>

    </Layout>
  );
}

export default RideAnalysis;