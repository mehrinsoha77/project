import { Stage } from "@/components/discover/Stage";
import { readDiscover } from "@/lib/discover-data";

export const dynamic = "force-static";

export default function Discover2() {
  return <Stage screen={2} d={readDiscover()} />;
}
