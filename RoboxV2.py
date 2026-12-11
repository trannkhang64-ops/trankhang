-- LocalScript: Menu Nut Tron Den Dinh Sat Khung • Keo Gian Phong To Thu Nho • Full Tinh Nang + ESP Dinh Vi
local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local CoreGui = game:GetService("CoreGui")

local player = Players.LocalPlayer
if not player then
	player = Players.PlayerAdded:Wait()
end

local playerGui = player:FindFirstChildOfClass("PlayerGui") or player:WaitForChild("PlayerGui", 15)
if not playerGui then return end

local GUI_NAME = "BongDauBongCleanMenu"
local ESP_NAME = "BongDauBongESPFolder"

pcall(function()
	local oldGui = playerGui:FindFirstChild(GUI_NAME)
	if oldGui then oldGui:Destroy() end
	local oldEsp = CoreGui:FindFirstChild(ESP_NAME) or playerGui:FindFirstChild(ESP_NAME)
	if oldEsp then oldEsp:Destroy() end
end)

local connections = {}
local function bind(conn)
	if conn then table.insert(connections, conn) end
	return conn
end

local function clearAllBinds()
	for _, c in ipairs(connections) do
		if c and c.Connected then pcall(function() c:Disconnect() end) end
	end
	table.clear(connections)
end

local blockServerSend = true
local espEnabled = false
local loopDelay = 0.16

local function safeFireRemote(remoteObj, ...)
	if blockServerSend or not remoteObj then return false end
	local args = { ... }
	return pcall(function()
		if remoteObj:IsA("RemoteEvent") then
			remoteObj:FireServer(table.unpack(args))
		elseif remoteObj:IsA("RemoteFunction") then
			remoteObj:InvokeServer(table.unpack(args))
		end
	end)
end

local defaults = {
	walkSpeed = 16,
	jumpPower = 50,
	jumpHeight = 7.2,
	sliderSpeed = 120,
	sliderJump = 210,
	savedTexts = {},
	savedCanCollide = {},
	savedTransparency = {},
}

local function isValidNumber(val, minBound, maxBound)
	if typeof(val) ~= "number" or val ~= val or val == math.huge or val == -math.huge then
		return false
	end
	if minBound and val < minBound then return false end
	if maxBound and val > maxBound then return false end
	return true
end

local function getHumanoid()
	local char = player.Character
	return char and char:FindFirstChildOfClass("Humanoid")
end

local function getRootPart()
	local char = player.Character
	return char and (char:FindFirstChild("HumanoidRootPart") or char.PrimaryPart)
end

local function captureDefaults(hum)
	if not hum then return end
	if isValidNumber(hum.WalkSpeed, 4, 120) then defaults.walkSpeed = hum.WalkSpeed end
	if hum.UseJumpPower then
		if isValidNumber(hum.JumpPower, 10, 200) then defaults.jumpPower = hum.JumpPower end
	else
		if isValidNumber(hum.JumpHeight, 2, 40) then defaults.jumpHeight = hum.JumpHeight end
	end
end

do
	local initHum = getHumanoid()
	if initHum then captureDefaults(initHum) end
end

local function computeTargetJumpHeight(rawJumpVal)
	return math.clamp(math.floor((rawJumpVal or defaults.sliderJump) / 4), 7, 80)
end

local function applyJumpToHumanoid(hum, rawJumpVal)
	if not hum then return end
	if hum.UseJumpPower then
		hum.JumpPower = rawJumpVal
	else
		hum.JumpHeight = computeTargetJumpHeight(rawJumpVal)
	end
end

local function restoreJumpToHumanoid(hum)
	if not hum then return end
	if hum.UseJumpPower then
		hum.JumpPower = defaults.jumpPower
	else
		hum.JumpHeight = defaults.jumpHeight
	end
end

local function findBall()
	local root = getRootPart()
	local bestPart = nil
	local bestDist = math.huge
	for _, obj in ipairs(workspace:GetDescendants()) do
		if obj:IsA("BasePart") then
			local n = string.lower(obj.Name)
			if string.find(n, "ball") or string.find(n, "bong") or string.find(n, "orb") or string.find(n, "sphere") then
				if root then
					local d = (obj.Position - root.Position).Magnitude
					if d < bestDist then bestDist = d; bestPart = obj end
				elseif not bestPart then
					bestPart = obj
				end
			end
		end
	end
	return bestPart
end

local function findNearbyBalls(maxRange)
	local char = player.Character
	local root = getRootPart()
	local results = {}
	if not char or not root then return results end
	for _, obj in ipairs(workspace:GetDescendants()) do
		if obj:IsA("BasePart") and not obj.Anchored and not obj:IsDescendantOf(char) then
			local n = string.lower(obj.Name)
			if string.find(n, "ball") or string.find(n, "bong") or string.find(n, "orb") or string.find(n, "sphere") then
				if (obj.Position - root.Position).Magnitude <= (maxRange or 85) then
					table.insert(results, obj)
				end
			end
		end
	end
	return results
end

-- ================= TẠO SCREENGUI NGAY TRÊN PLAYERGAI =================
local screenGui = Instance.new("ScreenGui")
screenGui.Name = GUI_NAME
screenGui.ResetOnSpawn = false
screenGui.IgnoreGuiInset = true
screenGui.DisplayOrder = 100000
screenGui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
screenGui.Parent = playerGui

local function animateRainbowColor(obj, propName, speed, phase)
	if not obj then return end
	local h = ((phase or 0) / 360) % 1
	local spd = (speed or 90) / 360
	bind(RunService.RenderStepped:Connect(function(dt)
		if not obj or not obj.Parent then return end
		h = (h + spd * dt) % 1
		pcall(function() obj[propName] = Color3.fromHSV(h, 0.9, 1) end)
	end))
end

local function styleRainbowText(labelObj, speed, phase)
	if not labelObj or not (labelObj:IsA("TextLabel") or labelObj:IsA("TextButton")) then return end
	animateRainbowColor(labelObj, "TextColor3", speed or 100, phase or 0)
end

local function styleRainbowStroke(parentObj, thickness, speed, phase)
	if not parentObj then return nil end
	local ok, stroke = pcall(function()
		local s = Instance.new("UIStroke")
		s.Thickness = thickness or 2.5
		s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
		s.Parent = parentObj
		return s
	end)
	if ok and stroke then
		animateRainbowColor(stroke, "Color", speed or 110, phase or 0)
		return stroke
	end
	return nil
end

local function makeRound(obj, radius)
	if not obj then return end
	pcall(function()
		local c = Instance.new("UICorner")
		c.CornerRadius = radius or UDim.new(0, 12)
		c.Parent = obj
	end)
end

local function getViewport()
	local cam = workspace.CurrentCamera
	return cam and cam.ViewportSize or Vector2.new(1280, 720)
end

local function clampFrameIntoViewport(frameObj, nextPos, nextSize)
	local vp = getViewport()
	local w = nextSize and nextSize.X.Offset or math.max(40, frameObj.AbsoluteSize.X)
	local h = nextSize and nextSize.Y.Offset or math.max(40, frameObj.AbsoluteSize.Y)
	local absX = nextPos.X.Scale * vp.X + nextPos.X.Offset
	local absY = nextPos.Y.Scale * vp.Y + nextPos.Y.Offset
	local clampedX = math.clamp(absX, 4, math.max(4, vp.X - w - 4))
	local clampedY = math.clamp(absY, 4, math.max(4, vp.Y - h - 4))
	return UDim2.new(0, clampedX, 0, clampedY)
end

-- ================= NÚT TRÒN ĐEN CẦU VỒNG DÍNH SÁT KHUNG + KHUNG KÉO GIÃN =================
local CIRCLE_SIZE = 64
local freeCirclePos = UDim2.new(0, 22, 0.30, 0)
local isMenuOpen = false

local circleBtn = Instance.new("TextButton")
circleBtn.Name = "CircleBlackMenuBtn"
circleBtn.Size = UDim2.new(0, CIRCLE_SIZE, 0, CIRCLE_SIZE)
circleBtn.Position = freeCirclePos
circleBtn.BackgroundColor3 = Color3.fromRGB(4, 4, 7)
circleBtn.BorderSizePixel = 0
circleBtn.Font = Enum.Font.GothamBlack
circleBtn.TextSize = 11.5
circleBtn.Text = "MENU"
circleBtn.AutoButtonColor = false
circleBtn.Visible = true
circleBtn.Parent = screenGui

makeRound(circleBtn, UDim.new(1, 0))
styleRainbowStroke(circleBtn, 3, 125, 0)
styleRainbowText(circleBtn, 135, 45)

local mainFrame = Instance.new("Frame")
mainFrame.Name = "BigBlackMenuFrame"
mainFrame.Size = UDim2.new(0, 380, 0, 520)
mainFrame.Position = UDim2.new(0.5, -190, 0.5, -260)
mainFrame.BackgroundColor3 = Color3.fromRGB(6, 7, 11)
mainFrame.BorderSizePixel = 0
mainFrame.Visible = false
mainFrame.Parent = screenGui

makeRound(mainFrame, UDim.new(0, 16))
styleRainbowStroke(mainFrame, 3.2, 85, 20)

local function syncDockedCircleToFrame()
	if not isMenuOpen then return end
	local fx = mainFrame.AbsolutePosition.X
	local fy = mainFrame.AbsolutePosition.Y
	local dockPos = UDim2.new(0, fx - CIRCLE_SIZE + 4, 0, fy + 4)
	circleBtn.Position = clampFrameIntoViewport(circleBtn, dockPos, circleBtn.Size)
end

local function setMenuOpen(open)
	isMenuOpen = open == true
	mainFrame.Visible = isMenuOpen
	circleBtn.Text = isMenuOpen and "ĐÓNG" or "MENU"
	if isMenuOpen then
		mainFrame.Position = clampFrameIntoViewport(mainFrame, mainFrame.Position, mainFrame.Size)
		syncDockedCircleToFrame()
	else
		circleBtn.Position = clampFrameIntoViewport(circleBtn, freeCirclePos, circleBtn.Size)
	end
end

do
	local dragging = false
	local moved = false
	local dragStart = Vector2.zero
	local startPos = UDim2.new()
	local dragInput = nil

	bind(circleBtn.InputBegan:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch then
			dragging = true
			moved = false
			dragStart = input.Position
			startPos = UDim2.new(0, circleBtn.AbsolutePosition.X, 0, circleBtn.AbsolutePosition.Y)
			dragInput = input

			bind(input.Changed:Connect(function()
				if input.UserInputState == Enum.UserInputState.End and dragInput == input then
					local wasTap = not moved
					dragging = false
					dragInput = nil
					if wasTap then
						pcall(function() setMenuOpen(not isMenuOpen) end)
					end
				end
			end))
		end
	end))

	bind(UserInputService.InputChanged:Connect(function(input)
		if dragging and input == dragInput and not isMenuOpen then
			if input.UserInputType == Enum.UserInputType.MouseMovement or input.UserInputType == Enum.UserInputType.Touch then
				local delta = input.Position - dragStart
				if delta.Magnitude > 6 then moved = true end
				if moved then
					local rawPos = UDim2.new(0, startPos.X.Offset + delta.X, 0, startPos.Y.Offset + delta.Y)
					local clamped = clampFrameIntoViewport(circleBtn, rawPos, circleBtn.Size)
					freeCirclePos = clamped
					circleBtn.Position = clamped
				end
			end
		end
	end))
end

local header = Instance.new("Frame")
header.Name = "DragHeader"
header.Size = UDim2.new(1, -16, 0, 50)
header.Position = UDim2.new(0, 8, 0, 8)
header.BackgroundColor3 = Color3.fromRGB(11, 12, 18)
header.BorderSizePixel = 0
header.Parent = mainFrame
makeRound(header, UDim.new(0, 12))
styleRainbowStroke(header, 2, 105, 60)

local titleText = Instance.new("TextLabel")
titleText.Size = UDim2.new(1, -90, 1, 0)
titleText.Position = UDim2.new(0, 12, 0, 0)
titleText.BackgroundTransparency = 1
titleText.Text = "BÓNG ĐẤU BÓNG • MENU"
titleText.Font = Enum.Font.GothamBlack
titleText.TextSize = 14
titleText.TextXAlignment = Enum.TextXAlignment.Left
titleText.Parent = header
styleRainbowText(titleText, 95, 15)

local minBtn = Instance.new("TextButton")
minBtn.Size = UDim2.new(0, 72, 0, 34)
minBtn.Position = UDim2.new(1, -80, 0, 8)
minBtn.BackgroundColor3 = Color3.fromRGB(18, 20, 30)
minBtn.BorderSizePixel = 0
minBtn.Text = "THU NHỎ"
minBtn.Font = Enum.Font.GothamBlack
minBtn.TextSize = 11.5
minBtn.Parent = header
makeRound(minBtn, UDim.new(0, 10))
styleRainbowStroke(minBtn, 1.6, 120, 40)
styleRainbowText(minBtn, 120, 50)

bind(minBtn.MouseButton1Click:Connect(function() setMenuOpen(false) end))
bind(UserInputService.InputBegan:Connect(function(input, gp)
	if gp then return end
	if input.KeyCode == Enum.KeyCode.RightShift then setMenuOpen(not isMenuOpen) end
end))

local resizeHandle = Instance.new("TextButton")
resizeHandle.Name = "ResizeHandle"
resizeHandle.Size = UDim2.new(0, 28, 0, 28)
resizeHandle.Position = UDim2.new(1, -30, 1, -30)
resizeHandle.BackgroundColor3 = Color3.fromRGB(16, 18, 28)
resizeHandle.BorderSizePixel = 0
resizeHandle.Text = "⤡"
resizeHandle.Font = Enum.Font.GothamBlack
resizeHandle.TextSize = 14
resizeHandle.AutoButtonColor = false
resizeHandle.ZIndex = 6
resizeHandle.Parent = mainFrame
makeRound(resizeHandle, UDim.new(0, 8))
styleRainbowStroke(resizeHandle, 1.6, 125, 30)
styleRainbowText(resizeHandle, 125, 65)

do
	local resizing = false
	local startMouse = Vector2.zero
	local startSize = Vector2.new(380, 520)
	local activeInput = nil

	bind(resizeHandle.InputBegan:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch then
			resizing = true
			startMouse = input.Position
			startSize = mainFrame.AbsoluteSize
			activeInput = input
			bind(input.Changed:Connect(function()
				if input.UserInputState == Enum.UserInputState.End and activeInput == input then
					resizing = false
					activeInput = nil
				end
			end))
		end
	end))

	bind(UserInputService.InputChanged:Connect(function(input)
		if resizing and input == activeInput then
			if input.UserInputType == Enum.UserInputType.MouseMovement or input.UserInputType == Enum.UserInputType.Touch then
				local vp = getViewport()
				local fx = mainFrame.AbsolutePosition.X
				local fy = mainFrame.AbsolutePosition.Y
				local maxW = math.max(260, vp.X - fx - 8)
				local maxH = math.max(240, vp.Y - fy - 8)
				local delta = input.Position - startMouse
				local newW = math.clamp(startSize.X + delta.X, 260, math.min(640, maxW))
				local newH = math.clamp(startSize.Y + delta.Y, 240, math.min(760, maxH))
				mainFrame.Size = UDim2.new(0, math.floor(newW), 0, math.floor(newH))
				syncDockedCircleToFrame()
			end
		end
	end))
end

do
	local dragging = false
	local dragStart = Vector2.zero
	local startPos = UDim2.new()
	local dragInput = nil

	bind(header.InputBegan:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch then
			dragging = true
			dragStart = input.Position
			startPos = UDim2.new(0, mainFrame.AbsolutePosition.X, 0, mainFrame.AbsolutePosition.Y)
			dragInput = input

			bind(input.Changed:Connect(function()
				if input.UserInputState == Enum.UserInputState.End and dragInput == input then
					dragging = false
					dragInput = nil
				end
			end))
		end
	end))

	bind(UserInputService.InputChanged:Connect(function(input)
		if dragging and input == dragInput then
			if input.UserInputType == Enum.UserInputType.MouseMovement or input.UserInputType == Enum.UserInputType.Touch then
				local delta = input.Position - dragStart
				local rawPos = UDim2.new(0, startPos.X.Offset + delta.X, 0, startPos.Y.Offset + delta.Y)
				mainFrame.Position = clampFrameIntoViewport(mainFrame, rawPos, mainFrame.Size)
				syncDockedCircleToFrame()
			end
		end
	end))
end

local scrollArea = Instance.new("ScrollingFrame")
scrollArea.Name = "FeatureScroll"
scrollArea.Size = UDim2.new(1, -20, 1, -72)
scrollArea.Position = UDim2.new(0, 10, 0, 62)
scrollArea.BackgroundTransparency = 1
scrollArea.BorderSizePixel = 0
scrollArea.ScrollBarThickness = 6
scrollArea.CanvasSize = UDim2.new(0, 0, 0, 0)
scrollArea.AutomaticCanvasSize = Enum.AutomaticSize.Y
scrollArea.Parent = mainFrame

local listLayout = Instance.new("UIListLayout")
listLayout.Padding = UDim.new(0, 9)
listLayout.SortOrder = Enum.SortOrder.LayoutOrder
listLayout.Parent = scrollArea

-- ================= ESP ĐỊNH VỊ VỪA PHẢI =================
local espFolder = Instance.new("Folder")
espFolder.Name = ESP_NAME

local function clearESP()
	for _, item in ipairs(espFolder:GetChildren()) do
		pcall(function() item:Destroy() end)
	end
	espFolder.Parent = nil
end

local function updateESP()
	if not espEnabled then
		clearESP()
		return
	end
	local okParent = pcall(function() espFolder.Parent = CoreGui end)
	if not okParent or not espFolder.Parent then
		pcall(function() espFolder.Parent = playerGui end)
	end

	local myRoot = getRootPart()
	local myPos = myRoot and myRoot.Position or nil
	local activeKeys = {}
	local maxRange = 140

	for _, plr in ipairs(Players:GetPlayers()) do
		if plr ~= player and plr.Character then
			local tRoot = plr.Character:FindFirstChild("HumanoidRootPart") or plr.Character.PrimaryPart
			local dist = (myPos and tRoot) and math.floor((tRoot.Position - myPos).Magnitude) or nil
			if not dist or dist <= maxRange then
				local key = "Plr_" .. plr.Name
				activeKeys[key] = true

				local hl = espFolder:FindFirstChild(key .. "_HL")
				if not hl then
					hl = Instance.new("Highlight")
					hl.Name = key .. "_HL"
					hl.FillTransparency = 0.85
					hl.OutlineTransparency = 0.15
					hl.FillColor = Color3.fromRGB(0, 210, 255)
					hl.OutlineColor = Color3.fromRGB(0, 240, 170)
					hl.Parent = espFolder
				end
				hl.Adornee = plr.Character

				local tag = espFolder:FindFirstChild(key .. "_Tag")
				if not tag and tRoot then
					tag = Instance.new("BillboardGui")
					tag.Name = key .. "_Tag"
					tag.Size = UDim2.new(0, 126, 0, 22)
					tag.StudsOffset = Vector3.new(0, 3.2, 0)
					tag.AlwaysOnTop = true
					tag.Parent = espFolder

					local lbl = Instance.new("TextLabel")
					lbl.Name = "Lbl"
					lbl.Size = UDim2.new(1, 0, 1, 0)
					lbl.BackgroundColor3 = Color3.fromRGB(8, 9, 14)
					lbl.BackgroundTransparency = 0.25
					lbl.TextColor3 = Color3.fromRGB(160, 240, 255)
					lbl.Font = Enum.Font.GothamBold
					lbl.TextSize = 10.5
					lbl.Parent = tag
					pcall(function() Instance.new("UICorner", lbl).CornerRadius = UDim.new(0, 6) end)
				end
				if tag and tRoot then
					tag.Adornee = tRoot
					local lbl = tag:FindFirstChild("Lbl")
					if lbl then
						lbl.Text = plr.DisplayName .. (dist and (" • " .. dist .. "m") or "")
					end
				end
			end
		end
	end

	for idx, ball in ipairs(findNearbyBalls(maxRange)) do
		local key = "Ball_" .. tostring(idx) .. "_" .. tostring(ball:GetDebugId())
		activeKeys[key] = true
		local tag = espFolder:FindFirstChild(key .. "_Tag")
		if not tag then
			tag = Instance.new("BillboardGui")
			tag.Name = key .. "_Tag"
			tag.Size = UDim2.new(0, 96, 0, 18)
			tag.StudsOffset = Vector3.new(0, 1.8, 0)
			tag.AlwaysOnTop = true
			tag.Parent = espFolder

			local lbl = Instance.new("TextLabel")
			lbl.Name = "Lbl"
			lbl.Size = UDim2.new(1, 0, 1, 0)
			lbl.BackgroundColor3 = Color3.fromRGB(12, 10, 6)
			lbl.BackgroundTransparency = 0.3
			lbl.TextColor3 = Color3.fromRGB(255, 215, 90)
			lbl.Font = Enum.Font.GothamBold
			lbl.TextSize = 10
			lbl.Parent = tag
			pcall(function() Instance.new("UICorner", lbl).CornerRadius = UDim.new(0, 6) end)
		end
		tag.Adornee = ball
		local lbl = tag:FindFirstChild("Lbl")
		if lbl then
			local d = myPos and math.floor((ball.Position - myPos).Magnitude) or 0
			lbl.Text = "Bóng • " .. d .. "m"
		end
	end

	for _, child in ipairs(espFolder:GetChildren()) do
		local base = string.gsub(child.Name, "_HL$", "")
		base = string.gsub(base, "_Tag$", "")
		if not activeKeys[base] then
			pcall(function() child:Destroy() end)
		end
	end
end

-- ================= HỆ THỐNG BẬT / TẮT & SLIDER =================
local features = {}

local function makeFeature(id, label, defaultState, onApply, onTick)
	local item = {
		enabled = defaultState == true,
		onApply = onApply,
		onTick = onTick,
		setEnabled = nil,
	}

	local btn = Instance.new("TextButton")
	btn.Name = id .. "Btn"
	btn.Size = UDim2.new(1, -8, 0, 46)
	btn.BackgroundColor3 = Color3.fromRGB(10, 11, 17)
	btn.BorderSizePixel = 0
	btn.Font = Enum.Font.GothamBold
	btn.TextSize = 13
	btn.Parent = scrollArea

	makeRound(btn, UDim.new(0, 11))
	styleRainbowStroke(btn, 1.5, 85, 15)
	styleRainbowText(btn, 95, 25)

	local function paint()
		if item.enabled then
			btn.Text = label .. "  •  [BẬT]"
			btn.BackgroundColor3 = Color3.fromRGB(13, 33, 24)
		else
			btn.Text = label .. "  •  [TẮT]"
			btn.BackgroundColor3 = Color3.fromRGB(10, 11, 17)
		end
	end

	local function setEnabled(state)
		item.enabled = state == true
		paint()
		if item.onApply then pcall(item.onApply, item.enabled) end
	end

	bind(btn.MouseButton1Click:Connect(function() setEnabled(not item.enabled) end))

	item.setEnabled = setEnabled
	features[id] = item
	paint()
	if item.enabled and item.onApply then pcall(item.onApply, true) end
	return item
end

local function makeSlider(id, labelText, minVal, maxVal, initVal, onChanged)
	local currentVal = math.clamp(initVal, minVal, maxVal)

	loc