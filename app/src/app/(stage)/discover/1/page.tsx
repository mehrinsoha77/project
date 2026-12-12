import { Stage } from "@/components/discover/Stage";
import { readDiscover } from "@/lib/discover-data";

export const dynamic = "force-static";

export default function Discover1() {
  return <Stage screen={1} d={readDiscover()} />;
}
